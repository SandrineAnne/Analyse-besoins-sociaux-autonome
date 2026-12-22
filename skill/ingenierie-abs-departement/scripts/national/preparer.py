"""Fabrique un paquet de données par département pour l'outil autonome.

  python3 preparer.py [--organisation organisation.json] [86 87 …]     (sans numéro : toute la France)

L'organisation (nom, offre, logo, actions, partenaires) n'apparaît que dans ses propres départements."""
import argparse, base64, collections, json, os, re, struct, sys, time
from concurrent.futures import ProcessPoolExecutor
import moteur as N
from abs_kit import analyse, clair, collecte, completude, contenus, documents, livrables, nd, format as F
import neutre
import shapely, shapely.geometry as sg
S = os.path.join(N.RACINE, 'paquets')
os.makedirs(S, exist_ok=True)
PROPRE = {}
MUET = lambda *a: None
DATE = time.strftime('%Y-%m-%d')
CHAMPS = ('id', 'theme', 'libelle', 'unite', 'sens', 'source', 'millesime', 'type', 'note', 'definition')


AP = {}


ORIGINE = (dict(contenus.PISTES), list(contenus.PARTENAIRES))


def logo(chemin):
    """Image PNG ou JPG embarquée, avec ses dimensions (jamais déformée)."""
    b = open(chemin, 'rb').read()
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        l, h = struct.unpack('>II', b[16:24])
        return {'url': 'data:image/png;base64,' + base64.b64encode(b).decode(), 'l': l, 'h': h}
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            m, n = b[i + 1], struct.unpack('>H', b[i + 2:i + 4])[0]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, l = struct.unpack('>HH', b[i + 5:i + 9])
                return {'url': 'data:image/jpeg;base64,' + base64.b64encode(b).decode(), 'l': l, 'h': h}
            i += 2 + n
    sys.exit('Logo illisible (PNG ou JPG attendu) : ' + chemin)


def organisation(chemin):
    """organisation.json -> réglages des départements de l'organisation."""
    o = json.load(open(chemin, encoding='utf-8'))
    for k in ('organisme', 'departements'):
        if not o.get(k):
            sys.exit('organisation.json : « %s » est obligatoire.' % k)
    a = {k: o.get(k) for k in ('organisme', 'offre', 'mention', 'note_actions', 'titre_accompagnement', 'accompagnement', 'contact', 'donnees_a_fournir', 'actions_departement', 'hors')}
    if o.get('logo'):
        a['logo'] = logo(os.path.join(os.path.dirname(os.path.abspath(chemin)), o['logo']))
    clair.NOMS_DEP.update({str(k): v for k, v in (o.get('noms_departements') or {}).items()})
    for d in o['departements']:
        PROPRE[str(d)] = {'appui': {k: v for k, v in a.items() if v}, 'partenaires': o.get('partenaires'), 'pistes': o.get('pistes'), 'par_commune': o.get('par_commune') or {}}


def neutraliser(dep):
    # Un même processus traite plusieurs départements : repartir chaque fois des textes d'origine.
    contenus.PISTES.clear(); contenus.PISTES.update(ORIGINE[0]); contenus.PARTENAIRES[:] = ORIGINE[1]
    AP['a'] = PROPRE.get(dep, {}).get('appui')
    AP['c'] = PROPRE.get(dep, {}).get('par_commune') or {}
    contenus.PISTES.update(neutre.PISTES)
    contenus.PISTES.update(PROPRE.get(dep, {}).get('pistes') or {})
    contenus.PARTENAIRES[:] = PROPRE.get(dep, {}).get('partenaires') or neutre.PARTENAIRES


def n2(v, d=2):
    if v is None:
        return None
    v = round(v, d)
    return int(v) if v == int(v) else v


REMPL = [(re.compile(a), b) for a, b in (
    (r'(^|[.:;] )(CC|CA|CU) ', r'\1La \2 '), (r' ; La (CC|CA|CU) ', r' ; la \1 '), (r': La (CC|CA|CU) ', r': la \1 '), (r'\bde la commune\b', 'de l’intercommunalité'), (r'\bLa commune\b', 'L’intercommunalité'),
    (r'\bla commune\b', 'l’intercommunalité'), (r'\(commune\)', '(intercommunalité)'), (r'pour la commune', 'pour l’intercommunalité'), (r'^commune : ', 'intercommunalité : '))]


def adapter(o):
    """Textes d'une intercommunalité : « la commune » devient « l'intercommunalité »."""
    if isinstance(o, str):
        for a, b in REMPL:
            o = a.sub(b, o)
        return o
    if isinstance(o, (list, tuple)):
        return [adapter(x) for x in o]
    if isinstance(o, dict):
        return {k: adapter(v) for k, v in o.items()}
    return o


def a_faire_epci(d, f):
    k = d.get('ccas') or {}
    cias = k.get('cias') or []
    l = []
    if cias:
        l.append([3, 'Le CIAS existe dans le répertoire Sirene (%s, créé en %s) : signaler toute évolution.' % (cias[0]['nom'], (cias[0].get('creation') or '')[:4]), 'Intercommunalité, CIAS', 'Un CIAS doit présenter une ABS, comme un CCAS.'])
    else:
        l.append([1, 'Aucun CIAS n’est recensé dans le répertoire Sirene pour cette intercommunalité : confirmer.', 'Intercommunalité', 'Sans CIAS, l’ABS relève des CCAS des communes ; ce diagnostic peut leur servir de base commune.'])
    return l + [[x[0], x[1].replace('CCAS', 'CIAS'), x[2].replace('CCAS', 'CIAS'), x[3].replace('CCAS', 'CIAS')] for x in f if 'annuaire Service-public' not in x[1] and 'conservé son CCAS' not in x[1] and 'Population proche du seuil' not in x[1] and 'centre intercommunal' not in x[1]]


def ecarter(d):
    """Une part supérieure à 100 % vient d'un défaut du fichier source : elle est retirée, et la raison est écrite."""
    ec = set()
    for i in d['indicateurs']:
        v = i['valeurs'].get('COM')
        if v is not None and i['unite'].startswith('%') and i['type'] == 'taux' and v > 100:
            i['valeurs']['COM'] = None
            ec.add(i['id'])
    return ec


LONG = 40


def court(x):
    """Une liste de plusieurs centaines de lignes rend le rapport illisible : au-delà de 40, on renvoie à la source."""
    out = []
    for t, l in x:
        fin = l[-1:] if l and l[-1].startswith('n.d.') else []
        corps = l[:-1] if fin else l
        out.append((t, corps[:LONG] + ['… et %d autres lignes, à lire dans la source indiquée en annexe.' % (len(corps) - LONG)] + fin) if len(corps) > LONG + 5 else (t, l))
    return out


# Paris est à la fois une commune et un département : la comparer au département n'apprend rien. Le repère devient la France.
PARIS = [(re.compile(a), b) for a, b in ((r'que dans le département', 'qu’en France'), (r'la moyenne dans le département', 'la moyenne française'), (r'^Paris : ', 'France : '), (r'\(Paris : ', '(France : '), (r'celle dans le département', 'celle de la France'), (r'dans le département', 'en France'), (r'avec le département', 'avec la France'),
    (r'la moyenne du département', 'la moyenne nationale'), (r'proche du département', 'proche de la moyenne nationale'), (r'que le département', 'que la France'))]


def national(d):
    for i in d['indicateurs']:
        for c in ('valeurs', 'numerateur', 'denominateur'):
            i[c]['DEP'] = i[c].get('FR')


def vers_france(o):
    if isinstance(o, str):
        for a, b in PARIS:
            o = a.sub(b, o)
        return o
    if isinstance(o, (list, tuple)):
        return [vers_france(x) for x in o]
    return {k: vers_france(v) for k, v in o.items()} if isinstance(o, dict) else o


def fiche(code, meta, epcis):
    d = collecte.collecter(code, journal=MUET)
    ec = ecarter(d)
    if d['territoires']['DEP']['code'] == '75':
        national(d)
    analyse.analyser(d)
    r = analyse.premier_jet(d)
    ids = {m['id']: k for k, m in enumerate(meta)}
    for i in d['indicateurs']:
        if i['id'] not in ids:
            ids[i['id']] = len(meta)
            meta.append({c: i.get(c) for c in CHAMPS})
    vals, mil = {}, {}
    ep = (d['territoires'].get('EPCI') or {}).get('code')
    e = epcis.setdefault(ep, {'nom': d['territoires']['EPCI']['nom'], 'v': {}, 'eq': [d['equipements'][k]['valeurs'].get('EPCI') for k in d['equipements']], 'nb': d['nb_communes_epci']}) if ep else None
    for i in d['indicateurs']:
        k = ids[i['id']]
        m = meta[k]
        num, den = i['numerateur'].get('COM'), i['denominateur'].get('COM')
        vals[k] = [n2(i['valeurs'].get('COM'), 4), n2(num, 0), n2(den, 0), i['classe'], 1 if i['effectif_faible'] else 0]
        for lv, b in (('DEP', 'dep'), ('FR', 'fr')):
            if b not in m:
                m[b] = [n2(i['valeurs'].get(lv), 4), n2(i['numerateur'].get(lv), 0), n2(i['denominateur'].get(lv), 0)]
        if e is not None and str(k) not in e['v']:
            e['v'][str(k)] = [n2(i['valeurs'].get('EPCI'), 4), n2(i['numerateur'].get('EPCI'), 0), n2(i['denominateur'].get('EPCI'), 0)]
        if i['millesime'] != m['millesime']:
            mil[k] = i['millesime']
        if i['sens'] != m['sens']:
            mil.setdefault('s', {})[k] = i['sens']
        if i['definition'] != m['definition']:
            mil.setdefault('d', {})[k] = i['definition']
    th = {}
    for c, _ in d['themes']:
        g = [ids[i['id']] for i in documents.V.indicateurs_graphe(d, c)]
        th[c] = {'t': r['themes'][c]['message'], 's': clair.statut(d, c), 'p': r['themes'][c]['commentaire'],
                 'u': [list(x) for x in documents.tuiles_theme(d, c)], 'g': g, 'ng': documents.notes_graphe(d, c), 'nt': livrables.notes_theme(d, c), 'x': court(livrables._complements(d, c))}
    raisons = {ids[i['id']]: nd.cellule(d, i) for i in d['indicateurs'] if any(i['valeurs'].get(n) is None for n in ('COM', 'EPCI', 'DEP', 'FR') if n != 'EPCI' or ep)}
    for k in ids:
        if k in ec:
            raisons[ids[k]] = 'chiffre écarté : le fichier de la source compte plus de personnes que d’habitants'
    z = d.get('zonage_sante') or {}
    out = {'n': d['territoires']['COM']['nom'], 'e': ep, 'pg': d['territoires']['COM'].get('population_geo') or 0, 'po': sorted((N.COMMUNES.get(code) or {}).get('codesPostaux') or []), 'v': [vals.get(k) for k in range(len(meta))], 'm': mil,
           'eq': [d['equipements'][k]['valeurs'].get('COM') or 0 for k in d['equipements']], 'ag': d['ages']['parts'].get('COM'),
           'cc': [list(x) for x in livrables.chiffres_cles(d)], 'th': th, 'nd': raisons,
           're': r['resume'], 'en': [{'th': x['theme'], 'ti': x['titre'], 'co': x['constats']} for x in r['enjeux']], 'at': r['atouts'], 'se': r['sans_enjeu'], 'au': r['auteur'],
           'ac': [[x['priorite'], x['quoi'], x['qui'], x['pourquoi']] for x in completude.a_completer(d, AP.get('a') if (ep or code) not in (AP.get('a') or {}).get('hors', []) else None)],
           'zo': [[p['champ'], p['profession'], p['libelle'].split(' (')[0].replace('zone ', ''), 1 if p['penurie_max'] else 0] for p in z.get('professions') or []], 'zd': z.get('date_maj'),
           'ps': d.get('professionnels_commune') if d.get('professionnels_commune') is not None else None,
           'qp': [q['nom'] for q in d.get('qpv') or []], 'cp': ((d.get('ccas') or {}).get('comptes') or {}).get('exercices'), 'st': (d.get('ccas') or {}).get('statut')}
    if AP['c'].get(code) and ep not in (AP['a'] or {}).get('hors', []):
        out['ax'] = {k: v for k, v in AP['c'][code].items() if v}
    if len(code) == 9:
        out['ac'] = a_faire_epci(d, out['ac'])
        nom = out['n']
        out = adapter(out)
        out['n'] = nom
        out['mb'] = N.M_EPCI[code]
        for c, x in out['th'].items():
            x['u'] = [[a, b, '' if s.startswith(('intercommunalité :', 'ailleurs')) else s] + y for a, b, s, *y in x['u']]
    if d['territoires']['DEP']['code'] == '75':
        for c, x in out['th'].items():
            for k in ('t', 'p', 'u', 'ng', 'nt'):
                x[k] = vers_france(x[k])
        for k in ('cc', 're', 'en', 'at', 'se'):
            out[k] = vers_france(out[k])
    if d['erreurs']:
        out['er'] = d['erreurs']
    return out, d


def contours(dep):
    g = json.load(open(os.path.join(N.B, 'dep', 'contour_%s.json' % dep), encoding='utf-8'))
    codes = [f['properties']['code'] for f in g['features'] if f['properties']['code'] in N.COMMUNES]
    geo = [shapely.make_valid(sg.shape(f['geometry'])) for f in g['features'] if f['properties']['code'] in N.COMMUNES]
    nb = len(geo)
    tol = 0.0016 if nb > 150 else 0.0010
    simp = shapely.coverage_simplify(geo, tol)
    out = {}
    for c, a, b in zip(codes, simp, geo):
        p = a if not a.is_empty else b
        l = []
        for q in (p.geoms if hasattr(p, 'geoms') else [p]):
            if q.geom_type != 'Polygon' or (hasattr(p, 'geoms') and q.area < 4e-6 and len(p.geoms) > 1):
                continue
            pts = [(round(x * 1e4), round(y * 1e4)) for x, y in list(q.exterior.coords)[:-1]]
            r, px, py = [], 0, 0
            for x, y in pts:
                r += [x - px, y - py]
                px, py = x, y
            l.append(r)
        out[c] = l
    return out


def departement(dep):
    t0 = time.time()
    neutraliser(dep)
    meta, epcis, com, inconnu, err = [], {}, {}, collections.Counter(), collections.Counter()
    d = None
    for c in N.M_DEP[dep]:
        f, d = fiche(c, meta, epcis)
        com[c] = f
        for k, x in f['nd'].items():
            if nd.INCONNUE in x:
                inconnu[(meta[k]['id'], x)] += 1
        for k in f.get('er', {}):
            err[k] += 1
    ints = {}
    for e in sorted(N.M_EPCI):
        if N.territoire(e)['DEP']['code'] == dep:
            ints[e] = fiche(e, meta, epcis)[0]
    P = {'format': 1, 'int': ints, 'date': DATE, 'dep': {'code': dep, 'nom': N.DEPS[dep], **({'ref': 'France'} if dep == '75' else {})}, 'meta': meta, 'epci': epcis, 'com': com, 'contours': contours(dep),
         'eqm': [[k, v['libelle'], v['theme'], v['valeurs'].get('DEP') or 0] for k, v in d['equipements'].items()], 'ages': [x[1] for x in d['ages']['classes']], 'agd': d['ages']['parts'].get('DEP'),
         'themes': [[c, clair.NOMS[c], n] for c, n in d['themes']], 'sources': {k: [v['nom'], v['url']] for k, v in d['sources'].items()}, 'mil': d['millesimes'],
         'questions': contenus.QUESTIONS, 'pistes': contenus.PISTES, 'partenaires': contenus.PARTENAIRES, 'appui': PROPRE.get(dep, {}).get('appui'), 'non_publies': nd.phrase_non_publies(d)}
    with open(os.path.join(S, dep + '.json'), 'w', encoding='utf-8') as fo:
        json.dump(P, fo, ensure_ascii=False, separators=(',', ':'))
    return dep, len(com), round(time.time() - t0), os.path.getsize(os.path.join(S, dep + '.json')) / 1e6, inconnu, err


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Un paquet de données par département.')
    p.add_argument('--organisation', help='réglages de l\'organisation (voir organisation-modele.json)')
    p.add_argument('deps', nargs='*')
    a = p.parse_args()
    if a.organisation:
        organisation(a.organisation)
    N.brancher()
    collecte.collecter('45155', journal=MUET)  # charge les fichiers avant de répartir le travail
    deps = a.deps or [d for d in sorted(N.DEPS) if d != '976']  # Mayotte : sources quasi absentes
    tot, te = collections.Counter(), collections.Counter()
    with ProcessPoolExecutor(2) as ex:
        for dep, n, s, mo, inc, er in ex.map(departement, deps):
            print(dep, n, 'communes', s, 's', '%.1f Mo' % mo, dict(er), flush=True)
            tot += inc; te += er
    print('erreurs', te)
    for k, v in tot.most_common(60): print(v, k)
