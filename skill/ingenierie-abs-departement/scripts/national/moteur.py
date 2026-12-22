"""Moteur national : les calculs sont ceux de la ligne de commande (abs_kit.collecte, ouvertes, analyse, clair, nd).
Seul l'accès aux données change : au lieu d'interroger les services commune par commune, on lit les fichiers
nationaux déjà téléchargés dans brut/ et pq/. Les chiffres sont donc identiques à ceux des kits, par construction.
"""
import collections, csv, functools, gzip, json, os, sys
import duckdb
RACINE = os.path.abspath(os.environ.get('ABS_NATIONAL', 'donnees-nationales'))  # dossier de l'année : brut/, pq/, paquets/
B, PQ = os.path.join(RACINE, 'brut'), os.path.join(RACINE, 'pq')
if not os.path.isdir(B):
    sys.exit('Aucune donnée nationale dans %s : lancer d\'abord telecharger.py (dossier réglé par ABS_NATIONAL).' % RACINE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from abs_kit import geo, melodi, caf, autres, ouvertes, ccas, collecte  # noqa: E402


def J(n):
    with open(os.path.join(B, n), encoding='utf-8') as f:
        return json.load(f)


def C(n):
    csv.field_size_limit(10 ** 8)
    p = os.path.join(B, n)
    with open(p, 'rb') as f:
        gz = f.read(2) == b'\x1f\x8b'
    with (gzip.open(p, 'rt', encoding='utf-8-sig', newline='') if gz else open(p, encoding='utf-8-sig', newline='')) as f:
        yield from csv.DictReader(f, delimiter=';')


def nb(x):
    return float(x) if x not in (None, '') else None


# ------------------------------------------------------------------ découpage
COMMUNES = {c['code']: c for c in J('geo_communes.json') if c.get('codeEpci') or not c['code'].startswith(('975', '977', '98'))}
EPCIS = {e['code']: e for e in J('geo_epcis.json')}
DEPS = {d['code']: d['nom'] for d in J('geo_departements.json') if len(d['code']) == 2 or d['code'].startswith('97') and d['code'] not in ('975', '977', '978')}
M_EPCI, M_DEP = collections.defaultdict(list), collections.defaultdict(list)
for c in sorted(COMMUNES):
    x = COMMUNES[c]
    M_DEP[x['codeDepartement']].append(c)
    if x.get('codeEpci'):
        M_EPCI[x['codeEpci']].append(c)
ARM = {**{'751%02d' % i: '75056' for i in range(1, 21)}, **{'6938%d' % i: '69123' for i in range(1, 10)}, **{'132%02d' % i: '13055' for i in range(1, 17)}}
ANCIENNES = {x['code']: x['chefLieu'] for x in J('geo_deleguees.json') if x.get('chefLieu') and x['code'] not in COMMUNES}


def act(code):
    """Commune actuelle d'un code (arrondissement, commune déléguée ou associée)."""
    return ARM.get(code) or ANCIENNES.get(code) or code


class Nat(dict):
    """Valeurs par commune ; .get(code EPCI) renvoie l'agrégat de l'intercommunalité sans polluer .values()."""
    epci = None

    def get(self, k, d=None):
        if k in self:
            return self[k]
        if self.epci and len(k) == 9:
            return self.epci.get(k, d)
        return d


def niveau(t, n):
    """('COM'|'EPCI'|'DEP'|'FR', code) réellement visé pour le niveau n du territoire t."""
    if n == 'COM':
        return ('EPCI' if len(t['COM']['code']) == 9 else 'COM'), t['COM']['code']
    if n == 'FR':
        return 'FR', 'F'
    return (n, t[n]['code']) if t.get(n) else (None, None)


class Somme:
    """Sommes de champs par commune, intercommunalité, département et France (None si aucune valeur)."""

    def __init__(self):
        self.t = {}

    def ajouter(self, code, cle, v, dep=None):
        if v is None:
            return
        c = act(code)
        x = COMMUNES.get(c)
        lieux = [('FR', 'F'), ('COM', c)]
        d = dep or (x or {}).get('codeDepartement') or (code[:3] if code.startswith('97') else code[:2])
        lieux.append(('DEP', d))
        if x and x.get('codeEpci'):
            lieux.append(('EPCI', x['codeEpci']))
        for l in lieux:
            s = self.t.setdefault(l, {})
            s[cle] = s.get(cle, 0) + v

    def get(self, lieu, cle):
        return (self.t.get(lieu) or {}).get(cle)


# ------------------------------------------------------------------ Insee (Melodi)
_con = duckdb.connect()
_DIMS, _TAB = {}, {}
HORS = {'GEO', 'GEO_OBJECT', 'OBS_VALUE', 'OBS_STATUS', 'CONF_STATUS', 'FREQ', 'UNIT_MULT'}


def _dims(code):
    if code not in _DIMS:
        p = os.path.join(PQ, code + '.parquet')
        cols = [c for c in _con.execute("describe select * from '%s'" % p).df()['column_name'] if c not in HORS]
        _DIMS[code] = (p, {c: {str(r[0]) for r in _con.execute("select distinct %s from '%s'" % (c, p)).fetchall()} for c in cols},
                       'CONF_STATUS' in _con.execute("describe select * from '%s'" % p).df()['column_name'].tolist())
    return _DIMS[code]


def _table(code, fixe):
    """{(type, code): valeur} pour un croisement ; même règle que melodi.Jeu.valeur."""
    cle = (code, tuple(sorted(fixe.items())))
    if cle in _TAB:
        return _TAB[cle]
    p, dims, conf = _dims(code)
    val = ("case when max(CONF_STATUS)='C' then null else max(try_cast(OBS_VALUE as double)) end" if conf else "max(try_cast(OBS_VALUE as double))")

    def lire(w):
        q = "select GEO_OBJECT, GEO, %s, count(*) from '%s' where %s group by all" % (val, p, ' and '.join(w) or 'true')
        return _con.execute(q).fetchall()
    w = ["%s='%s'" % (k, v) for k, v in fixe.items()]
    w2 = w + ["%s='_T'" % k for k, v in dims.items() if k not in fixe and '_T' in v and k != 'TIME_PERIOD']
    out, vus = {}, set()
    for ty, g, v, n in lire(w2):
        k = ('FR', g) if ty == 'FRANCE' else (ty, g)
        vus.add(k)
        if n == 1:
            out[k] = v
    if len(w2) != len(w):
        for ty, g, v, n in lire(w):
            k = ('FR', g) if ty == 'FRANCE' else (ty, g)
            if k not in vus and n == 1:
                out[k] = v
    _TAB[cle] = out
    return out


class Jeu:
    def __init__(self, jeu, t, periodes=None):
        self.code, self.t = melodi.JEUX[jeu], t
        d = _dims(self.code)[1]['TIME_PERIOD']
        self._per = sorted(d)
        self.france_metro = self.code == 'DS_FILOSOFI_CC'
        self.lieux = {}
        for n in ('COM', 'EPCI', 'DEP', 'FR'):
            ty, c = niveau(t, n)
            if ty:
                self.lieux[n] = ('FR', 'FM' if self.france_metro else 'F') if ty == 'FR' else (ty, c)

    def periodes(self):
        return self._per

    def derniere(self):
        return self._per[-1]

    def valeur(self, n, **fixe):
        if n not in self.lieux:
            return None
        f = {k: str(v) for k, v in fixe.items()}
        f.setdefault('TIME_PERIOD', self._per[-1])
        return _table(self.code, f).get(self.lieux[n])


# ------------------------------------------------------------------ CAF
_D = J('caf_dates.json')
CAFS = {}


def _caf_charger():
    a = Somme()
    for r in C('caf_ben.csv'):
        for k in ('indfoy_ndur', 'indnbp_ndur', 'indfoy_rsa', 'indfoy_ppa', 'indfoy_ndural'):
            a.ajouter(r['numcomdo'], k, nb(r[k]))
    CAFS['BEN'] = a
    a = Somme()
    for r in C('caf_ben_avant.csv'):
        for k in ('indfoy_ndur', 'indfoy_rsa'):
            a.ajouter(r['numcomdo'], k, nb(r[k]))
    CAFS['AV'] = a
    for f, cle in (('caf_qf400.csv', 'QF'), ('caf_age60.csv', 'A60')):
        a = CAFS[cle] = Somme()
        for r in C(f):
            a.ajouter(r['numcomdo'], 'indfoy_ndur', nb(r['indfoy_ndur']))
    m, i = CAFS['Seul avec enfant à charge'], CAFS['Seul sans enfant à charge'] = Somme(), Somme()
    for r in C('caf_sitfam.csv'):
        CAFS[r['sitfam']].ajouter(r['numcomdo'], 'indfoy_ndur', nb(r['indfoy_ndur']))


def caf_sommes(jeu, champs, t, dtref, filtre=None, niveaux=None):
    cle = {'ndur_s_qf_400_com_f': 'QF', 's_age_10_com_f': 'A60'}.get(jeu) or (('BEN' if dtref == _D['der'] else 'AV') if jeu == 's_ben_com_f' else filtre.split('"')[1])
    out = {}
    for n in ('COM', 'EPCI', 'DEP', 'FR'):
        l = niveau(t, n)
        if l[0]:
            out[n] = {c: CAFS[cle].get(l, c) for c in champs}
    return out


def _dernier(f, id_, an):
    out = {}
    for r in C(f):
        k = r[id_] if id_ else 'F'
        if k not in out or r[an] > out[k][an]:
            out[k] = r
    return out


@functools.lru_cache(None)
def _pe():
    return {n: _dernier('caf_pe_%s.csv' % s, i, 'annee') for n, s, i in (('COM', 'com', 'numcom'), ('EPCI', 'epci', 'numepci'), ('DEP', 'dep', 'numdep'), ('FR', 'nat', None))}


def petite_enfance(t):
    out, an = {}, None
    for n in ('COM', 'EPCI', 'DEP', 'FR'):
        ty, c = niveau(t, n)
        r = _pe()[ty].get(c) if ty else None
        if r:
            s = {'COM': 'com', 'EPCI': 'epci', 'DEP': 'dep', 'FR': 'nat'}[ty]
            out[n] = {'tx': nb(r.get('txcouv_' + s))}
            if n in ('COM', 'DEP') and an is None:
                an = int(r['annee'])
    return out, an


@functools.lru_cache(None)
def _pl():
    return {n: _dernier('caf_pl_%s.csv' % s, i, 'dtreffre') for n, s, i in (('COM', 'com', 'numcomdo'), ('EPCI', 'epci', 'numepci'), ('DEP', 'dep', 'numdep'), ('FR', 'nat', None))}


def caf_couverture(t):
    out = {}
    for n in ('COM', 'EPCI', 'DEP', 'FR'):
        ty, c = niveau(t, n)
        if ty:
            r = _pl()[ty].get(c)
            out[n] = {'dtreffre': r['dtreffre'], 'txcouv_aah': nb(r['txcouv_aah']), 'txcouv_aeeh': nb(r['txcouv_aeeh'])} if r else None
    return out


@functools.lru_cache(None)
def _quartiers():
    out = {}
    for cle, ci, cn in (('iris', 'numirisd', 'nomiris'), ('qpv', 'numqp24', 'nomqpv')):
        qf = {}
        for r in C('caf_qf_%s.csv' % cle):
            q = qf.setdefault((r['numcomdo'], r[ci]), {'bas': 0, 'tot': 0})
            v = nb(r['indfoy_ndur']) or 0
            q['tot'] += v
            if r['qf_400'] == 'Moins de 400 euros':
                q['bas'] += v
        par = collections.defaultdict(list)
        for r in C('caf_ben_%s.csv' % cle):
            a = nb(r['indfoy_ndur']) or 0
            q = qf.get((r['numcomdo'], r[ci])) or {}
            nom = r[cn] or r[ci]
            par[act(r['numcomdo'])].append({'code': r[ci], 'nom': nom.title() if (r[cn] or '').isupper() else nom, 'allocataires': a, 'rsa': nb(r['indfoy_rsa']), 'ppa': nb(r['indfoy_ppa']), 'al': nb(r['indfoy_ndural']), 'asf': nb(r['indfoy_asf']),
                                            'part_rsa': round(100.0 * (nb(r['indfoy_rsa']) or 0) / a, 1) if a >= 20 else None,
                                            'part_bas_revenus': round(100.0 * q['bas'] / q['tot'], 1) if q.get('tot', 0) >= 20 else None})
        for c, l in par.items():
            if cle == 'iris' and len(l) < 2:
                continue
            out.setdefault(c, {})[cle] = {'date': _D['der'][:7], 'zones': sorted(l, key=lambda x: -(x['part_bas_revenus'] or 0))}
    return out


# ------------------------------------------------------------------ DARES
_DD = J('dares_dates.json')


@functools.lru_cache(None)
def _dares():
    s = Somme()
    for r in C('dares.csv'):
        if r['code_departement'] == 'NA':  # totaux déjà agrégés
            continue
        s.ajouter(r['code_commune'], ('der' if r['date'] == _DD[0] else 'avant') + '|' + r['tranche_d_age'], nb(r['nombre_de_demandeurs_d_emploi']), dep=r['code_departement'])
    return s


def dares(t):
    out = {'date': _DD[0], 'date_avant': _DD[1]}
    for n in ('COM', 'EPCI', 'DEP', 'FR'):
        l = niveau(t, n)
        if l[0]:
            out[n] = _dares().t.get(l, {})
    return out


# ------------------------------------------------------------------ DPE
@functools.lru_cache(None)
def _dpe():
    s = Somme()
    for d in DEPS:
        r = J('dep/dpe2_%s.json' % d)
        for a in r.get('aggs', []):
            c = {x['value']: x['total'] for x in a.get('aggs', [])}
            s.ajouter(str(a['value']), 'total', a['total'], dep=d)
            s.ajouter(str(a['value']), 'fg', c.get('F', 0) + c.get('G', 0), dep=d)
    r = J('dpe_france.json')  # total national, y compris les diagnostics sans commune
    c = {x['value']: x['total'] for x in r['aggs']}
    s.t[('FR', 'F')] = {'total': r['total'], 'fg': c.get('F', 0) + c.get('G', 0)}
    return s


def dpe(t):
    out = {}
    for n in ('COM', 'EPCI', 'DEP', 'FR'):
        l = niveau(t, n)
        if l[0]:
            out[n] = {'total': _dpe().get(l, 'total') or 0, 'fg': _dpe().get(l, 'fg') or 0}
    return out


# ------------------------------------------------------------------ APL, zonage, écoles, QPV, annuaire
@functools.lru_cache(None)
def _apl(cle):
    tab = autres._apl_table(cle)
    s = Somme()
    for c, (a, p) in tab['communes'].items():
        s.ajouter(c, 'n', a * p)
        s.ajouter(c, 'd', p)
    return tab['annee'], s


def apl(t, cles=('mg', 'inf', 'kine', 'dent', 'sf')):
    out = {}
    for cle in cles:
        an, s = _apl(cle)
        val = {}
        for n in ('COM', 'EPCI', 'DEP', 'FR'):
            l = niveau(t, n)
            if l[0]:
                a, b = s.get(l, 'n'), s.get(l, 'd')
                val[n] = a / b if a is not None and b else None
        out[cle] = {'annee': an, 'valeurs': val, 'profession': autres.APL_FICHIERS[cle][1], 'unite': autres.APL_FICHIERS[cle][2]}
    return out


@functools.lru_cache(None)
def _zonage():
    tab = autres._zonage_table()
    pop, pire = collections.Counter(), collections.Counter()
    for c, v in tab.items():
        d = c[:3] if c.startswith('97') else c[:2]
        pop[d] += v['pop']
        for z, _, p in autres.ZONAGE_PROFESSIONS:
            if v[z][0].startswith(p):
                pire[(d, z)] += v['pop']
    return tab, pop, pire


def _zonage_epci(code, dep):
    """Intercommunalité : pour chaque profession, la catégorie où vit la plus grande part des habitants."""
    tab, pop, pire = _zonage()
    prof, maj = [], None
    for z, lib, p in autres.ZONAGE_PROFESSIONS:
        poids, dates = collections.Counter(), []
        for c in M_EPCI[code]:
            if c in tab:
                poids[tab[c][z][0]] += tab[c]['pop'] or 1
                dates.append(tab[c][z][1])
                maj = tab[c].get('date_maj')
        if not poids:
            raise autres.ErreurSource('intercommunalité absente du fichier de zonage')
        niv = poids.most_common(1)[0][0]
        part = round(100.0 * pire[(dep, z)] / (pop[dep] or 1))
        prof.append({'champ': z, 'profession': lib, 'niveau': niv, 'libelle': autres.ZONAGE_LIBELLES.get(niv, niv or 'non renseigné'), 'date_arrete': max(dates or ['']),
                     'penurie_max': niv.startswith(p), 'part_dep_penurie_max': part, 'generale_dep': part >= 50})
    return {'date_maj': maj, 'professions': prof}


def zonage_sante(t):
    code = t['COM']['code']
    if len(code) == 9:
        return _zonage_epci(code, t['DEP']['code'])
    tab, pop, pire = _zonage()
    l = tab.get(code) or tab.get({'75056': '75101', '69123': '69381', '13055': '13201'}.get(code, ''))
    if not l:
        raise autres.ErreurSource('territoire absent du fichier de zonage')
    d = code[:3] if code.startswith('97') else code[:2]
    prof = []
    for z, lib, p in autres.ZONAGE_PROFESSIONS:
        niv, date = l[z]
        part = round(100.0 * pire[(d, z)] / (pop[d] or 1))
        prof.append({'champ': z, 'profession': lib, 'niveau': niv, 'libelle': autres.ZONAGE_LIBELLES.get(niv, niv or 'non renseigné'),
                     'date_arrete': date, 'penurie_max': niv.startswith(p), 'part_dep_penurie_max': part, 'generale_dep': part >= 50})
    return {'date_maj': l.get('date_maj'), 'professions': prof}


@functools.lru_cache(None)
def _ips():
    out = {}
    for cle, f in (('ecoles', 'ips_ecoles.csv'), ('colleges', 'ips_colleges.csv')):
        L = list(C(f))
        der = max(r['rentree_scolaire'] for r in L)
        com, sums, ref, fr = collections.defaultdict(list), Somme(), {}, None
        for r in L:
            if r['rentree_scolaire'] != der:
                continue
            try:
                v = float(r['ips'])
            except (TypeError, ValueError):
                v = None
            c = act(r['code_insee_de_la_commune'])
            nom = r.get('nom_de_l_etablissement') or r.get('nom_de_l_etablissment') or ''
            com[c].append({'nom': nom.title(), 'secteur': r.get('secteur'), 'ips': v})
            if v is not None and str(r.get('secteur', '')).startswith('public'):
                sums.ajouter(c, 'n', v)
                sums.ajouter(c, 'd', 1)
            d = (COMMUNES.get(c) or {}).get('codeDepartement')
            try:
                ref[d] = float(r['ips_departemental'])
                fr = float(r['ips_national'])
            except (TypeError, ValueError, KeyError):
                pass
        for l in com.values():
            l.sort(key=lambda x: (x['ips'] is None, x['ips'] or 0))
        out[cle] = (der, com, sums, ref, fr)
    return out


def ips(t):
    code = t['COM']['code']
    membres = M_EPCI[code] if len(code) == 9 else [code]
    res = {'ecoles': [], 'colleges': [], 'rentree': {}, 'reference': {}, 'reference_colleges': {}}
    for cle in ('ecoles', 'colleges'):
        der, com, sums, ref, fr = _ips()[cle]
        l = [x for c in membres for x in com.get(c, [])]
        if not l:
            continue
        res['rentree'][cle] = der
        res[cle] = sorted(l, key=lambda x: (x['ips'] is None, x['ips'] or 0))
        res['reference' if cle == 'ecoles' else 'reference_colleges'] = {'DEP': ref.get(t['DEP']['code']), 'FR': fr}
        if cle == 'ecoles' and t.get('EPCI'):
            a = sums.t.get(('EPCI', t['EPCI']['code']))
            if a:
                res['moyenne_epci'] = a['n'] / a['d']
    return res


@functools.lru_cache(None)
def _qpv():
    out = collections.defaultdict(list)
    for r in C('qpv.csv'):
        out[act(r['code_insee_commune'])].append({'code': r['code_quartier'], 'nom': r['nom_quartier']})
    return out


def _membres(t):
    c = t['COM']['code']
    return M_EPCI[c] if len(c) == 9 else [c]


def qpv(t):
    return [q for c in _membres(t) for q in _qpv().get(c, [])]


@functools.lru_cache(None)
def _annuaire():
    cc, fs = collections.defaultdict(list), collections.defaultdict(list)
    for r in J('annuaire.json'):
        p = r.get('pivot')
        try:
            p = json.loads(p) if isinstance(p, str) else p
        except ValueError:
            p = []
        types = [x.get('type_service_local') for x in (p or [])]
        l = {'nom': r.get('nom'), 'commune': r.get('code_insee_commune')}
        if any(x in ('ccas', 'cias') for x in types):
            cc[act(r.get('code_insee_commune') or '')].append(dict(l, type='CIAS' if 'cias' in types else 'CCAS'))
        else:
            fs[act(r.get('code_insee_commune') or '')].append(l)
    return cc, fs


def annuaire(t):
    cc, fs = _annuaire()
    codes = t['EPCI']['communes'] if t.get('EPCI') else _membres(t)
    com = t['COM']['code']
    return {'ccas': [x for c in codes for x in cc.get(c, []) if c == com or x['type'] == 'CIAS'], 'france_services': [x for c in codes for x in fs.get(c, [])], 'erreur': None}


# ------------------------------------------------------------------ démographie des généralistes
@functools.lru_cache(None)
def _ameli():
    tot, p60 = collections.Counter(), collections.Counter()
    for r in J('ameli.json'):
        d = r['departement']
        if d == '999' and r['libelle_departement'] != 'FRANCE':
            continue
        if r['classe_age'] in ('tout_age', 'inconnu'):
            continue
        n = r['effectif'] or 0
        tot[d] += n
        if r['classe_age'][:2] in ('60', '65', '70'):
            p60[d] += n
    return tot, p60


def ameli_mg_60(dep):
    tot, p60 = _ameli()
    f = lambda d: {'total': tot[d], 'plus60': p60[d], 'part': round(100.0 * p60[d] / tot[d], 1) if tot[d] else None}
    return {'annee': J('ameli_an.json'), 'DEP': f(dep), 'FR': f('999')}


# ------------------------------------------------------------------ CCAS
@functools.lru_cache(None)
def _sirene():
    par, cias = collections.defaultdict(list), collections.defaultdict(list)
    for d in DEPS:
        for x in J('dep/sirene_%s.json' % d):
            (par if x['nj'] == '7361' else cias)[x['commune'] if x['nj'] == '7361' else x['epci']].append(x)
    return par, cias


@functools.lru_cache(None)
def _balances():
    der = J('balances_der.json')
    L = collections.defaultdict(lambda: collections.defaultdict(list))
    for a in range(der - 2, der + 1):
        for r in C('balances_%d.csv' % a):
            L[r['siren']][(str(a), r['ident'], r['nomen'])].append({'compte': r['compte'], 'sd': nb(r['sd']), 'sc': nb(r['sc'])})
    ann = collections.defaultdict(list)
    for r in C('balances_annexes.csv'):
        if r['lbudg'] not in ann[r['siren']]:
            ann[r['siren']].append(r['lbudg'])
    out = {}
    for s, b in L.items():
        ex = {}
        for (a, _, nom), lignes in b.items():
            v = ccas.synthese(lignes, nom or '')
            ex[a] = v if a not in ex else {k: ex[a][k] + v[k] for k in v}
        out[s] = {'dernier_exercice': der, 'exercices': ex, 'annexes': ann.get(s, []), 'nomenclature': {a: n for a, _, n in b}}
    return out


def repertoire(t):
    out = {'actifs': [], 'sections': [], 'fermes': [], 'cias': []}
    par, cias = _sirene()
    code = t['COM']['code']
    for x in par.get(code, []):
        e = {'nom': x['nom'], 'siren': x['siren'], 'creation': x['creation']}
        if x['etat'] != 'A':
            out['fermes'].append(e)
        elif 'SECTION' in x['nom'].upper() or ccas._autre_commune(x['nom'], t['COM']['nom']):
            out['sections'].append(e)
        else:
            out['actifs'].append(e)
    ep = code if len(code) == 9 else (t.get('EPCI') or {}).get('code')
    out['cias'] = [{'nom': x['nom'], 'siren': x['siren'], 'creation': x['creation']} for x in cias.get(ep, []) if x['etat'] == 'A'] if ep else []
    return out


# ------------------------------------------------------------------ résumés nationaux déjà faits par la skill (RPPS, FINESS…)
_MEMO = {}


def _fusion(d, plus):
    """Rattache arrondissements et anciennes communes à la commune actuelle ; prépare les agrégats d'intercommunalité."""
    n = Nat()
    for c, v in d.items():
        a = act(c)
        n[a] = plus(n[a], v) if a in n else v
    n.epci = {}
    for e, m in M_EPCI.items():
        x = None
        for c in m:
            if c in n:
                x = n[c] if x is None else plus(x, n[c])
        if x is not None:
            n.epci[e] = x
    return n


def _plus_dict(a, b):
    return {k: ((a.get(k) or 0) + (b.get(k) or 0)) if a.get(k) is not None or b.get(k) is not None else None for k in {**a, **b}}


def _plus_strict(a, b):
    return {k: None if a.get(k) is None or b.get(k) is None else a[k] + b[k] for k in a}


def _pl_lovac(a, b):
    return [None if x is None or y is None else x + y for x, y in zip(a, b)]


def resume(nom, construire):
    if nom in _MEMO:
        return _MEMO[nom]
    r = _RESUME(nom, construire)
    if nom == 'finess2':
        r['etablissements'] = _fusion(r['etablissements'], lambda a, b: a + b)
        r['places'] = _fusion(r['places'], _plus_dict)
    elif nom == 'rpps2':
        r['communes'] = _fusion(r['communes'], _plus_dict)
    elif nom == 'inclusion':
        r = _fusion(r, lambda a, b: a + b)
    elif nom == 'ssmsi_vif':
        r['communes'] = _fusion(r['communes'], _plus_strict)
        r['communes'].epci = {}
    elif nom == 'lovac':
        r['com'] = _fusion(r['com'], _pl_lovac)
        r['com'].epci = {}
    elif nom == 'precarite2':
        f = lambda a, b: None if a is None or b is None else a + b
        r['com'] = _fusion(r['com'], f)
        r['com'].epci = r['epci']
        if 'com_avant' in r:
            r['com_avant'] = _fusion(r['com_avant'], f)
            r['com_avant'].epci = {}
    _MEMO[nom] = r
    return r


def _lovac_t(t):
    """Même règle que la skill, avec l'intercommunalité comme territoire principal si besoin."""
    L, v = _LOVAC(t)
    c = t['COM']['code']
    if len(c) == 9:
        _, w = _LOVAC({'COM': {'code': '00000'}, 'DEP': t['DEP'], 'EPCI': {'communes': M_EPCI[c]}})
        v['COM'] = w.get('EPCI')
    return L, v


def _niveaux(t):
    out = {'COM': _membres(t), 'DEP': t['DEP']['communes'], 'FR': None}
    if t.get('EPCI'):
        out['EPCI'] = t['EPCI']['communes']
    return out


_FM = {}


def _menages_metropole():
    if 'v' not in _FM:
        _FM['v'] = _table('DS_RP_MENAGES_COMP', {'TPH': '_T', 'PCS': '_T', 'OCS': 'DW_MAIN', 'RP_MEASURE': 'DWELLINGS', 'TIME_PERIOD': sorted(_dims('DS_RP_MENAGES_COMP')[1]['TIME_PERIOD'])[-1]})[('FR', 'FM')]
    return _FM['v']


_RESUME, _LOVAC = ouvertes._resume, ouvertes.lovac


def brancher():
    """Remplace les accès réseau de la skill par les fichiers nationaux."""
    _caf_charger()
    melodi.Jeu = Jeu
    caf.dates = lambda jeu, t: _D['dates']
    caf.sommes, caf.petite_enfance = caf_sommes, petite_enfance
    autres.apl, autres.ips, autres.qpv, autres.annuaire, autres.zonage_sante = apl, ips, qpv, annuaire, zonage_sante
    ouvertes._resume = resume
    ouvertes.lovac, ouvertes.dares, ouvertes.caf_couverture, ouvertes.dpe = _lovac_t, dares, caf_couverture, dpe
    ouvertes.ameli_mg_60, ouvertes._menages_metropole, ouvertes._niveaux = ameli_mg_60, _menages_metropole, _niveaux
    ouvertes.caf_quartiers = lambda t: _quartiers().get(t['COM']['code'], {})
    ccas.repertoire = repertoire
    ccas.comptes = lambda siren, n=3: _balances().get(siren)
    geo.territoire = territoire
    collecte.ThreadPoolExecutor = _Sequentiel  # tout est en mémoire : inutile d'ouvrir des fils


class _Sequentiel:
    def __init__(self, *a, **k): pass
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def map(self, f, l): return [f(x) for x in l]


def territoire(code):
    if len(code) == 9:
        m = M_EPCI[code]
        dep = collections.Counter(COMMUNES[c]['codeDepartement'] for c in m).most_common(1)[0][0]
        com = {'code': code, 'nom': EPCIS[code]['nom'], 'population_geo': sum(COMMUNES[c].get('population') or 0 for c in m), 'type': 'EPCI'}
        ep = None
        reg = ''
    else:
        x = COMMUNES[code]
        dep, reg = x['codeDepartement'], x.get('codeRegion')
        com = {'code': code, 'nom': x['nom'], 'population_geo': x.get('population'), 'surface_ha': x.get('surface'), 'centre': (x.get('centre') or {}).get('coordinates'), 'codes_postaux': x.get('codesPostaux', [])}
        e = x.get('codeEpci')
        ep = {'code': e, 'nom': EPCIS[e]['nom'], 'communes': M_EPCI[e], 'population_geo': sum(COMMUNES[c].get('population') or 0 for c in M_EPCI[e])} if e else None
    return {'COM': com, 'DEP': {'code': dep, 'nom': DEPS[dep], 'communes': M_DEP[dep]}, 'REG': {'code': reg, 'nom': None}, 'FR': {'code': 'F', 'nom': 'France'}, 'EPCI': ep}
