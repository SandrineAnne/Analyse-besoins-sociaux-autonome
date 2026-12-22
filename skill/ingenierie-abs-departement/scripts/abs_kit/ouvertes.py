"""Sources ouvertes complémentaires : offre de santé et médico-sociale (FINESS, RPPS, ameli),
emploi (DARES), prestations handicap (CAF), violences intrafamiliales (SSMSI), performance
énergétique des logements (ADEME) et offre d'insertion (data·inclusion).

Les gros fichiers nationaux sont téléchargés une fois, résumés par commune et mis en cache :
une seconde ABS dans le même département ne les relit pas.
Aucune donnée nominative n'est conservée : seuls des effectifs et des noms de structures.
"""
import collections
import csv
import gzip
import io
import json
import os
import shutil
import urllib.parse
import urllib.request

from .reseau import CACHE, AGENT, lire_json, ErreurSource

DG = 'https://www.data.gouv.fr/api/1/datasets/r/'
RES = {
    'finess_etab': DG + '98f3161f-79ff-4f16-8f6a-6d571a80fea2',
    'finess_equip': DG + '1c295b5d-6575-467c-abe9-32e7753ca1cb',
    'rpps': DG + 'fffda7e9-0ea2-4c35-bba0-4496f3af935d',
    'di_services': DG + 'de4856b8-bb67-4b79-83bd-038e846a1774',
    'di_structures': DG + '915c05e8-77ea-44f6-9837-0f1eff897a54',
    'ssmsi_com': DG + '604d71b8-337d-4869-9226-49e01bae87df',
    'lovac_com': DG + '2e0417b4-902d-4c60-90e7-bf5df148cb87',
    'lovac_dep': DG + '42a34c0a-7c97-4463-b00e-5913ea5f7077',
    'lovac_fr': DG + '7a6544d9-8932-443c-a82e-ce3ed19feaf8',
    'prec_com': DG + '554f8513-55d5-4587-a337-e5d83f0c5731',
    'prec_epci': DG + 'aa9bfc3a-cf51-4492-8432-eee1e87529ef',
    'prec_dep': DG + '717bf7d6-30e7-4846-8853-a1b4a9e82338',
    'ssmsi_dep': DG + '2b27a675-e3bf-41ef-a852-5fb9ab483967',
}
DARES = 'https://data.dares.travail-emploi.gouv.fr/api/explore/v2.1/catalog/datasets/dares_defm_communales-brutes/records'
CAF = 'https://data.caf.fr/api/explore/v2.1/catalog/datasets/%s/records'
AMELI = 'https://data.ameli.fr/api/explore/v2.1/catalog/datasets/demographie-effectifs-et-les-densites/records'
ADEME = 'https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/values_agg'

SOURCES = {
    'FINESS': {'nom': 'FINESS, établissements sanitaires, sociaux et médico-sociaux, et leurs capacités', 'url': 'https://www.data.gouv.fr/datasets/finess-extraction-du-fichier-des-etablissements', 'licence': 'Licence ouverte Etalab 2.0'},
    'RPPS': {'nom': 'Annuaire Santé (RPPS), professionnels de santé par lieu d’exercice', 'url': 'https://www.data.gouv.fr/datasets/annuaire-sante-extractions-des-donnees-en-libre-acces-des-professionnels-intervenant-dans-le-systeme-de-sante-rpps', 'licence': 'Licence ouverte Etalab 2.0'},
    'AMELI': {'nom': 'Assurance Maladie, démographie des professionnels de santé libéraux', 'url': 'https://data.ameli.fr/explore/dataset/demographie-effectifs-et-les-densites/', 'licence': 'Licence ouverte Etalab 2.0'},
    'DARES': {'nom': 'DARES, inscrits à France Travail par commune (catégories A, B, C)', 'url': 'https://www.data.gouv.fr/datasets/inscrits-a-france-travail-donnees-communales-trimestrielles-brutes', 'licence': 'Licence ouverte Etalab 2.0'},
    'CAFTX': {'nom': 'CNAF, taux de couverture des prestations légales (AAH, AEEH)', 'url': 'https://data.caf.fr/explore/dataset/txcouv_pl_com/', 'licence': 'Licence ouverte Etalab 2.0'},
    'SSMSI': {'nom': 'SSMSI, base communale de la délinquance enregistrée', 'url': 'https://www.data.gouv.fr/datasets/bases-statistiques-communale-departementale-et-regionale-de-la-delinquance-enregistree-par-la-police-et-la-gendarmerie-nationales', 'licence': 'Licence ouverte Etalab 2.0'},
    'DPE': {'nom': 'ADEME, diagnostics de performance énergétique des logements existants', 'url': 'https://data.ademe.fr/datasets/dpe03existant', 'licence': 'Licence ouverte Etalab 2.0'},
    'PREC': {'nom': 'Ecolab (ministère chargé de l’écologie), ménages en précarité énergétique liée au logement, d’après l’Insee', 'url': 'https://www.data.gouv.fr/datasets/6abd223ad8aba7d3653ab90f/', 'licence': 'Licence ouverte Etalab 2.0'},
    'LOVAC': {'nom': 'LOVAC, logements vacants du parc privé (DGFiP et Cerema, pour le ministère chargé du logement)', 'url': 'https://www.data.gouv.fr/datasets/61816c6e23197bb34835228e/', 'licence': 'Licence ouverte Etalab 2.0'},
    'NAV': {'nom': 'Insee, recensement : trajets domicile-travail', 'url': 'https://api.insee.fr/melodi', 'licence': 'Licence ouverte Etalab 2.0'},
    'CCAS': {'nom': 'DGFiP, balances comptables des établissements publics locaux (comptes des CCAS)', 'url': 'https://www.data.gouv.fr/datasets/555b6f18c751df4cc7190c79/', 'licence': 'Licence ouverte Etalab 2.0'},
    'SIRENE': {'nom': 'Recherche d’entreprises, répertoire Sirene (existence des CCAS et CIAS)', 'url': 'https://recherche-entreprises.api.gouv.fr', 'licence': 'Licence ouverte Etalab 2.0'},
    'INCL': {'nom': 'data·inclusion, référentiel de l’offre d’insertion sociale et professionnelle', 'url': 'https://www.data.gouv.fr/datasets/referentiel-de-loffre-dinsertion-sociale-et-professionnelle-data-inclusion', 'licence': 'Licence ouverte Etalab 2.0'},
}

# Catégories FINESS retenues, regroupées par thème de l'ABS (code catégorie -> thème)
FINESS_THEMES = {
    'sante': {'101', '355', '292', '106', '109', '362', '128', '129', '365', '603', '604', '124', '636', '156', '425', '161',
              '620', '627', '617', '638', '645', '637', '347'},
    'enfance': {'230', '228', '190', '189', '177', '175', '176', '166', '286', '295', '344'},
    'age': {'500', '202', '207', '354', '209', '460', '463', '381'},
    'handicap': {'183', '186', '192', '195', '194', '182', '255', '370', '382', '437', '448', '449', '246', '247', '198', '379', '445', '446', '609'},
    'services': {'214', '219', '442', '443', '640', '256', '257', '258', '259', '165', '178', '180', '197', '213', '608', '340', '271'},
}
RPPS_PROF = {  # libellé RPPS -> (clé, mode retenu)
    'Infirmier': 'inf', 'Masseur-Kinésithérapeute': 'kine', 'Chirurgien-Dentiste': 'dent', 'Sage-Femme': 'sf',
    'Orthophoniste': 'ortho', 'Psychologue': 'psy',
}


# ---------------------------------------------------------------- outils
def _fichier(nom, ext):
    os.makedirs(os.path.join(CACHE, 'ouvertes'), exist_ok=True)
    return os.path.join(CACHE, 'ouvertes', nom + ext)


def telecharger(cle):
    """Télécharge en flux un fichier national (mis en cache) et renvoie son chemin."""
    ext = {'di_services': '.parquet', 'di_structures': '.parquet', 'ssmsi_com': '.parquet'}.get(cle, '.csv')
    chemin = _fichier(cle, ext)
    if os.path.exists(chemin) and os.path.getsize(chemin) > 1000:
        return chemin
    req = urllib.request.Request(RES[cle], headers={'User-Agent': AGENT})
    with urllib.request.urlopen(req, timeout=600) as r, open(chemin + '.part', 'wb') as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(chemin + '.part', chemin)
    return chemin


def _json(url, params):
    """GET JSON, accepte une réponse compressée."""
    req = urllib.request.Request(url + '?' + urllib.parse.urlencode(params, doseq=True), headers={'User-Agent': AGENT, 'Accept-Encoding': 'gzip'})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    if data[:2] == b'\x1f\x8b':
        data = gzip.decompress(data)
    return json.loads(data.decode('utf-8'))


def _resume(nom, construire):
    """Résumé national mis en cache (json)."""
    chemin = _fichier(nom, '.json')
    if os.path.exists(chemin):
        with open(chemin, encoding='utf-8') as f:
            return json.load(f)
    res = construire()
    with open(chemin, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False)
    return res


def _somme(par_com, codes, cle=None):
    tot, vu = 0.0, False
    for c in codes:
        v = par_com.get(c)
        if v is None:
            continue
        v = v.get(cle) if cle else v
        if v is not None:
            tot += v
            vu = True
    return tot if vu else 0.0


def _niveaux(t):
    """{niveau: liste de codes communes} ; FR = None (somme nationale)."""
    out = {'COM': [t['COM']['code']], 'DEP': t['DEP']['communes'], 'FR': None}
    if t.get('EPCI'):
        out['EPCI'] = t['EPCI']['communes']
    return out


# ---------------------------------------------------------------- Logement : précarité énergétique, vacance durable
def _nb(x):
    x = ''.join(c for c in str(x or '') if c.isdigit())
    return int(x) if x else None


def _lignes(cle, sep, enc):
    with open(telecharger(cle), encoding=enc, newline='') as f:
        for l in csv.DictReader(f, delimiter=sep):
            yield {(k or '').strip(): (v or '').strip() for k, v in l.items() if k is not None}


def _precarite():
    """{annee, com, epci, dep} : ménages en précarité énergétique logement (dernière année du fichier)."""
    def construire():
        out = {}
        for cle, champ in (('com', 'geocode_commune'), ('epci', 'geocode_epci'), ('dep', 'geocode_departement')):
            lignes = list(_lignes('prec_' + cle, ',', 'utf-8-sig'))
            dates = sorted({l['date_mesure'] for l in lignes})
            out['annee'] = dates[-1][:4]
            out[cle] = {l[champ]: _nb(l['valeur']) for l in lignes if l['date_mesure'] == dates[-1]}
            if cle == 'com' and len(dates) > 1:
                out['annee_avant'] = dates[-2][:4]
                out['com_avant'] = {l[champ]: _nb(l['valeur']) for l in lignes if l['date_mesure'] == dates[-2]}
        return out
    return _resume('precarite2', construire)


def _menages_metropole():
    """Nombre de ménages en France métropolitaine (le fichier de précarité ne couvre que la métropole)."""
    from . import melodi
    d = lire_json(melodi.API + '/data/' + melodi.JEUX['MENC'], [('GEO', 'FRANCE-FM'), ('TPH', '_T'), ('PCS', '_T'), ('OCS', 'DW_MAIN'), ('RP_MEASURE', 'DWELLINGS'), ('maxResult', 100)])
    obs = sorted((x['dimensions']['TIME_PERIOD'], x['measures']['OBS_VALUE_NIVEAU']['value']) for x in d['observations']
                 if x['dimensions'].get('TPH') == '_T' and x['dimensions'].get('PCS') == '_T')
    return obs[-1][1]


def _lovac():
    """Vacance de plus de 2 ans du parc privé : dernière édition. « s » = secret statistique (moins de 11 logements)."""
    def construire():
        lignes = list(_lignes('lovac_com', ';', 'cp1252'))
        cols = lignes[0].keys()
        ed = max(c[-2:] for c in cols if c.startswith('pp_vacant_plus_2ans_'))
        pa = max(c[-2:] for c in cols if c.startswith('ff_pp_total_'))
        code = next(c for c in cols if c.startswith('CODGEO'))

        def fiche(l):
            return [_nb(l['pp_vacant_plus_2ans_' + ed]), _nb(l['pp_vacant_' + ed]), _nb(l['ff_pp_total_' + pa])]
        out = {'edition': '20' + ed, 'parc': '20' + pa, 'com': {l[code]: fiche(l) for l in lignes}}
        out['dep'] = {l['DEP']: fiche(l) for l in _lignes('lovac_dep', ';', 'cp1252')}
        fr = {l['Millésime']: l for l in _lignes('lovac_fr', ';', 'cp1252')}
        out['fr'] = [_nb(fr['20' + ed]['pp_vacant_plus_2ans']), _nb(fr['20' + ed]['pp_vacant']), _nb(fr['20' + pa]['ff_pp_total'])]
        return out
    return _resume('lovac', construire)


def lovac(t):
    """{niveau: [vacants > 2 ans, vacants, parc privé]} ; l'intercommunalité n'est donnée que si le secret touche moins de 10 % de son parc."""
    L = _lovac()
    v = {'COM': L['com'].get(t['COM']['code']), 'DEP': L['dep'].get(t['DEP']['code']), 'FR': L['fr']}
    if t.get('EPCI'):
        l = [L['com'][c] for c in t['EPCI']['communes'] if c in L['com']]
        ok = [x for x in l if x[0] is not None and x[2]]
        parc = sum(x[2] or 0 for x in l)
        if ok and parc and sum(x[2] for x in ok) >= 0.9 * parc:
            v['EPCI'] = [sum(x[0] for x in ok), sum(x[1] or 0 for x in ok), sum(x[2] for x in ok)]
    return L, v


# ---------------------------------------------------------------- FINESS
def _finess():
    def construire():
        etabs, cat = {}, {}
        with open(telecharger('finess_etab'), encoding='utf-8', errors='replace') as f:
            for r in csv.reader(f, delimiter=';'):
                if r and r[0] == 'structureet' and len(r) > 20:
                    dep = r[13]
                    com = (dep + r[12]) if len(dep) == 2 else (dep[:2] + r[12])  # DOM : code département sur 3 chiffres
                    th = next((k for k, v in FINESS_THEMES.items() if r[18] in v), None)
                    cat[r[1]] = (com, r[18])
                    if th:
                        etabs.setdefault(com, []).append({'nom': (r[4] or r[3]).strip(), 'categorie': r[19].strip(), 'code_cat': r[18], 'theme': th, 'finess': r[1]})
        places = collections.defaultdict(lambda: collections.Counter())
        with open(telecharger('finess_equip'), encoding='utf-8', errors='replace') as f:
            for r in csv.reader(f, delimiter=';'):
                if not r or r[0] != 'equipementsocial' or r[1] not in cat or len(r) < 19:
                    continue
                com, c = cat[r[1]]
                cap = r[18] or r[9]
                try:
                    cap = float(cap)
                except ValueError:
                    continue
                if c in ('500', '202') and r[4] == '11' and r[2] != '177':
                    places[com]['hebergement_pa'] += cap
                elif c in ('354', '209') and r[2] == '358' and r[6].startswith('7'):
                    places[com]['ssiad_pa'] += cap
        return {'etablissements': etabs, 'places': {k: dict(v) for k, v in places.items()}}
    return _resume('finess2', construire)


# ---------------------------------------------------------------- RPPS
def _rpps():
    def construire():
        centres = {k for k, v in _finess_cat().items() if v in ('124', '603', '636')}
        vus = collections.defaultdict(set)
        vus_dep = collections.defaultdict(set)
        vus_fr = collections.defaultdict(set)
        csv.field_size_limit(10 ** 7)
        with open(telecharger('rpps'), encoding='utf-8', errors='replace') as f:
            r = csv.reader(f, delimiter='|')
            next(r, None)
            for l in r:
                if len(l) < 40 or not l[36]:
                    continue
                prof, mode, com, pid = l[10], l[18], l[36], l[1]
                if prof == 'Médecin':
                    if 'générale' not in l[16].lower():
                        continue
                    if not (mode.startswith('Lib') or (mode == 'Salarié' and l[21] in centres)):
                        continue
                    cle = 'mg'
                elif prof in RPPS_PROF and mode.startswith('Lib'):
                    cle = RPPS_PROF[prof]
                else:
                    continue
                vus[(com, cle)].add(pid)
                vus_dep[(com[:3] if com.startswith('97') else com[:2], cle)].add(pid)
                vus_fr[cle].add(pid)
        out = {'communes': {}, 'departements': {}, 'france': {k: len(s) for k, s in vus_fr.items()}}
        for (com, cle), s in vus.items():
            out['communes'].setdefault(com, {})[cle] = len(s)
        for (dep, cle), s in vus_dep.items():
            out['departements'].setdefault(dep, {})[cle] = len(s)
        return out
    return _resume('rpps2', construire)


def _finess_cat():
    chemin = _fichier('finess_categories', '.json')
    if os.path.exists(chemin):
        return json.load(open(chemin, encoding='utf-8'))
    out = {}
    with open(telecharger('finess_etab'), encoding='utf-8', errors='replace') as f:
        for r in csv.reader(f, delimiter=';'):
            if r and r[0] == 'structureet' and len(r) > 20:
                out[r[1]] = r[18]
    json.dump(out, open(chemin, 'w', encoding='utf-8'))
    return out


def ameli_mg_60(dep):
    """Part des médecins généralistes libéraux de 60 ans ou plus (département, France), dernière année."""
    an = _json(AMELI, {'select': 'max(annee) as a', 'limit': 1})['results'][0]['a'][:4]
    out = {'annee': an}
    for niv, w in (('DEP', 'departement="%s"' % dep), ('FR', 'departement="999" AND libelle_departement="FRANCE"')):
        rows = _json(AMELI, {'select': 'classe_age, sum(effectif) as n', 'group_by': 'classe_age', 'limit': 100,
                             'where': 'annee=date\'%s\' AND profession_sante="Ensemble des médecins généralistes" AND libelle_sexe="tout sexe" AND %s' % (an, w)})['results']
        tot = sum(r['n'] or 0 for r in rows if r['classe_age'] not in ('tout_age', 'inconnu'))
        p60 = sum(r['n'] or 0 for r in rows if r['classe_age'][:2] in ('60', '65', '70'))
        out[niv] = {'total': tot, 'plus60': p60, 'part': round(100.0 * p60 / tot, 1) if tot else None}
    return out


# ---------------------------------------------------------------- DARES
def dares(t):
    der = _json(DARES, {'select': 'date', 'where': 'categorie="ABC"', 'order_by': 'date desc', 'limit': 1})['results'][0]['date']
    avant = '%d-%s' % (int(der[:4]) - 4, der[5:])
    out = {'date': der, 'date_avant': avant}
    nv = _niveaux(t)
    for niv, codes in nv.items():
        if codes is None:
            w = 'categorie="ABC" AND sexe="Total" AND code_departement!="NA"'  # lignes « NA » : totaux déjà agrégés
        elif niv == 'DEP':
            w = 'categorie="ABC" AND sexe="Total" AND code_departement="%s"' % t['DEP']['code']
        else:
            w = 'categorie="ABC" AND sexe="Total" AND code_commune IN (%s)' % ','.join('"%s"' % c for c in codes)
        rows = _json(DARES, {'select': 'date, tranche_d_age, sum(nombre_de_demandeurs_d_emploi) as n', 'group_by': 'date, tranche_d_age',
                             'where': w + ' AND date IN ("%s","%s")' % (der, avant), 'limit': 100})['results']
        out[niv] = {('avant' if r['date'] == avant else 'der') + '|' + r['tranche_d_age']: r['n'] for r in rows}
    return out


# ---------------------------------------------------------------- CAF : couverture AAH, AEEH
def caf_couverture(t):
    out = {}
    for niv, jeu, w in (('COM', 'txcouv_pl_com', 'numcomdo="%s"' % t['COM']['code']),
                        ('EPCI', 'txcouv_pl_epci', 'numepci="%s"' % (t.get('EPCI') or {}).get('code')),
                        ('DEP', 'txcouv_pl_dep', 'numdep="%s"' % t['DEP']['code']),
                        ('FR', 'txcouv_pl_nat', None)):
        if niv == 'EPCI' and not t.get('EPCI'):
            continue
        p = {'order_by': 'dtreffre desc', 'limit': 1}
        if w:
            p['where'] = w
        try:
            r = _json(CAF % jeu, p)['results']
        except Exception:
            r = []
        out[niv] = r[0] if r else None
    return out


# ---------------------------------------------------------------- SSMSI
def _ssmsi():
    def construire():
        import pyarrow.parquet as pq
        tab = pq.read_table(telecharger('ssmsi_com'), filters=[('indicateur', '=', 'Violences physiques intrafamiliales')]).to_pandas()
        an = int(tab['annee'].max())
        tab = tab[tab['annee'] == an]
        com = {}
        for _, l in tab.iterrows():
            com[str(l['CODGEO_2026'])] = {'n': None if l['est_diffuse'] != 'diff' else float(l['nombre']),
                                         'pop': None if l['insee_pop'] != l['insee_pop'] else float(l['insee_pop'])}
        dep = {}
        with open(telecharger('ssmsi_dep'), encoding='utf-8', errors='replace') as f:
            r = csv.DictReader(f, delimiter=';')
            for l in r:
                if l.get('indicateur') == 'Violences physiques intrafamiliales' and str(l.get('annee')) == str(an):
                    code = l.get('Code_departement') or l.get('Code.département') or l.get('code_departement') or list(l.values())[0]
                    try:
                        dep[code] = {'n': float(l['nombre']), 'pop': float(l['insee_pop'])}
                    except (KeyError, ValueError):
                        pass
        return {'annee': an, 'communes': com, 'departements': dep}
    return _resume('ssmsi_vif', construire)


# ---------------------------------------------------------------- ADEME : DPE
def dpe(t):
    def agg(params):
        p = dict(params, field='etiquette_dpe', size=0)
        r = _json(ADEME, p)
        c = {a['value']: a['total'] for a in r.get('aggs', [])}
        return {'total': r.get('total', 0), 'fg': c.get('F', 0) + c.get('G', 0)}
    cle = _fichier('dpe_%s' % t['COM']['code'], '.json')
    if os.path.exists(cle):
        return json.load(open(cle, encoding='utf-8'))
    out = {'COM': agg({'code_insee_ban_eq': t['COM']['code']}), 'DEP': agg({'code_departement_ban_eq': t['DEP']['code']})}
    if t.get('EPCI'):
        out['EPCI'] = agg({'code_insee_ban_in': ','.join(t['EPCI']['communes'])})
    fr = _fichier('dpe_FR', '.json')
    if not os.path.exists(fr):
        json.dump(agg({}), open(fr, 'w'))
    out['FR'] = json.load(open(fr))
    json.dump(out, open(cle, 'w'))
    return out


# ---------------------------------------------------------------- data·inclusion
def _inclusion():
    def construire():
        import pyarrow.parquet as pq
        cols = ['structure_id', 'nom', 'code_insee', 'thematiques', 'source']
        s = pq.read_table(telecharger('di_services'), columns=cols).to_pylist()
        st = {r['id']: r['nom'] for r in pq.read_table(telecharger('di_structures'), columns=['id', 'nom']).to_pylist()}
        out = {}
        for r in s:
            c = r.get('code_insee')
            if not c:
                continue
            themes = sorted({x.split('--')[0] for x in (r.get('thematiques') or [])})
            out.setdefault(c, []).append({'service': r['nom'], 'structure': st.get(r['structure_id']) or '', 'themes': themes, 'source': r.get('source')})
        return out
    return _resume('inclusion', construire)


THEMES_INCLUSION = {
    'difficultes-administratives-ou-juridiques': 'accès aux droits et démarches', 'remobilisation': 'lien social et remobilisation',
    'logement-hebergement': 'logement et hébergement', 'equipement-et-alimentation': 'alimentation et équipement', 'famille': 'famille et parentalité',
    'numerique': 'numérique', 'lecture-ecriture-calcul': 'français et savoirs de base', 'preparer-sa-candidature': 'recherche d’emploi',
    'trouver-un-emploi': 'recherche d’emploi', 'choisir-un-metier': 'orientation professionnelle', 'se-former': 'formation', 'creer-une-entreprise': 'création d’entreprise',
    'sante': 'santé', 'mobilite': 'mobilité', 'gestion-financiere': 'budget et argent', 'handicap': 'handicap', 'accompagnement-social-et-professionnel-personnalise': 'accompagnement social et professionnel',
}


# ---------------------------------------------------------------- assemblage
def enrichir(d, t, journal=print):
    """Ajoute à `d` les indicateurs et l'offre recensée tirés des sources complémentaires.
    `t` : territoire complet (geo.territoire), avec les listes de communes."""
    from .collecte import Catalogue
    cat = Catalogue()
    err = d.setdefault('erreurs', {})
    nv = _niveaux(t)
    com = t['COM']['code']
    ind = {i['id']: i for i in d['indicateurs']}

    def essai(nom, f):
        try:
            return f()
        except Exception as e:  # une source absente n'empêche pas les autres
            err[nom] = '%s : %s' % (type(e).__name__, str(e)[:200])
            return None

    def par_niveau(fonction):
        return {n: fonction(n) for n in nv}

    pop = (ind.get('pop') or {}).get('valeurs', {})
    num80 = (ind.get('part_80plus') or {}).get('numerateur', {})
    pop1564 = (ind.get('activite') or {}).get('denominateur', {})

    # --- Emploi : DARES
    D = essai('DARES', lambda: dares(t))
    if D:
        def n(niv, quand, age='Total'):
            return (D.get(niv) or {}).get('%s|%s' % (quand, age))
        de = par_niveau(lambda v: n(v, 'der'))
        cat.ajouter('defm_abc', 'insertion', 'Demandeurs d’emploi inscrits à France Travail (catégories A, B, C)', 'pour 100 personnes de 15-64 ans', 1, 'DARES', D['date'],
                    par_niveau(lambda v: 100.0 * de[v] / pop1564[v] if de.get(v) and pop1564.get(v) else None),
                    'Inscrits tenus de rechercher un emploi (catégories A, B, C), rapportés à la population de 15 à 64 ans (recensement %s).' % d['millesimes'].get('rp'), de, pop1564)
        cat.ajouter('defm_jeunes', 'insertion', 'Part des moins de 25 ans parmi les demandeurs d’emploi', '%', 1, 'DARES', D['date'],
                    par_niveau(lambda v: 100.0 * n(v, 'der', 'Moins de 25 ans') / de[v] if de.get(v) and n(v, 'der', 'Moins de 25 ans') is not None else None),
                    'Demandeurs d’emploi de moins de 25 ans, catégories A, B, C.', par_niveau(lambda v: n(v, 'der', 'Moins de 25 ans')), de)
        cat.ajouter('defm_seniors', 'insertion', 'Part des 50 ans ou plus parmi les demandeurs d’emploi', '%', 0, 'DARES', D['date'],
                    par_niveau(lambda v: 100.0 * n(v, 'der', '50 ans et plus') / de[v] if de.get(v) and n(v, 'der', '50 ans et plus') is not None else None),
                    'Demandeurs d’emploi de 50 ans ou plus, catégories A, B, C.', par_niveau(lambda v: n(v, 'der', '50 ans et plus')), de)
        av = par_niveau(lambda v: n(v, 'avant'))
        cat.ajouter('evol_defm', 'insertion', 'Évolution du nombre de demandeurs d’emploi', '%', 1, 'DARES', '%s-%s' % (D['date_avant'], D['date']),
                    par_niveau(lambda v: 100.0 * (de[v] - av[v]) / av[v] if de.get(v) is not None and av.get(v) else None),
                    'Variation du nombre d’inscrits en catégories A, B, C entre %s et %s.' % (D['date_avant'], D['date']), de, av, type_='evolution')

    # --- Handicap : couverture AAH et AEEH
    C = essai('CAFTX', lambda: caf_couverture(t))
    if C:
        dt = next((x['dtreffre'][:7] for x in C.values() if x), None)
        for k, lib, defi in (('aah', 'Population couverte par l’allocation aux adultes handicapés (AAH)', 'Allocataires de l’AAH et membres de leur foyer, parmi la population.'),
                             ('aeeh', 'Population couverte par l’allocation d’éducation de l’enfant handicapé (AEEH)', 'Allocataires de l’AEEH et membres de leur foyer, parmi la population.')):
            cat.ajouter(k, 'handicap', lib, '%', 1, 'CAFTX', dt, par_niveau(lambda v: (C.get(v) or {}).get('txcouv_' + k)),
                        defi + ' Taux publié arrondi à l’unité : seul un écart d’au moins 2 points est signalé.', type_='taux', note='arrondi')

    # --- Violences intrafamiliales : SSMSI
    S = essai('SSMSI', _ssmsi)
    if S:
        c = S['communes'].get(com) or {}
        dep = S['departements'].get(t['DEP']['code']) or {}
        fr_n = sum(v['n'] for v in S['departements'].values())
        fr_p = sum(v['pop'] for v in S['departements'].values())
        val = {'COM': 1000.0 * c['n'] / c['pop'] if c.get('n') is not None and c.get('pop') else None,
               'DEP': 1000.0 * dep['n'] / dep['pop'] if dep.get('pop') else None,
               'FR': 1000.0 * fr_n / fr_p if fr_p else None}
        cat.ajouter('vif', 'menages', 'Violences physiques intrafamiliales enregistrées', 'pour 1 000 habitants', 1, 'SSMSI', str(S['annee']), val,
                    'Victimes de violences physiques dans le cadre familial enregistrées par la police et la gendarmerie. Non diffusé quand les effectifs sont trop faibles. '
                    'Ces chiffres reflètent aussi la propension à porter plainte.',
                    {'COM': c.get('n'), 'DEP': dep.get('n'), 'FR': fr_n}, {'COM': c.get('pop'), 'DEP': dep.get('pop'), 'FR': fr_p})

    # --- Logement : DPE F ou G
    P = essai('DPE', lambda: dpe(t))
    if P:
        cat.ajouter('dpe_fg', 'logement', 'Logements classés F ou G parmi les DPE réalisés', '%', 1, 'DPE', 'depuis juillet 2021',
                    {v: (100.0 * P[v]['fg'] / P[v]['total'] if P.get(v) and P[v]['total'] else None) for v in P},
                    'Part des étiquettes F ou G parmi les diagnostics de performance énergétique réalisés depuis juillet 2021 (ventes, locations). '
                    'Ce ne sont pas tous les logements, mais ceux qui ont été diagnostiqués.',
                    {v: P[v]['fg'] for v in P}, {v: P[v]['total'] for v in P})
        cat.liste[-1]['den_min'] = 100  # en dessous de 100 diagnostics, la part n'est pas comparée

    # --- Logement : précarité énergétique (tous les ménages) et vacance de plus de 2 ans
    men = {v: ((ind.get('menages') or {}).get('valeurs') or {}).get(v) for v in nv}
    E1 = essai('PREC', _precarite)
    if E1:
        nb = {'COM': E1['com'].get(com), 'DEP': E1['dep'].get(t['DEP']['code']), 'FR': sum(x or 0 for x in E1['dep'].values())}
        if t.get('EPCI'):
            nb['EPCI'] = E1['epci'].get(t['EPCI']['code'])
        base = dict(men)
        base['FR'] = essai('PREC', _menages_metropole)
        val = {v: (100.0 * nb[v] / base[v] if nb.get(v) is not None and base.get(v) else None) for v in nv}
        cat.ajouter('precarite_energetique', 'logement', 'Ménages en précarité énergétique (indicateur en cours de revue)', '% des ménages', 0, 'PREC', E1['annee'], val,
                    'Ménages parmi les 30 %% les plus modestes dont les dépenses d’énergie du logement dépassent 8 %% du revenu, rapportés aux ménages du recensement %s. '
                    'Son producteur le signale « en cours de revue » et ses valeurs communales changent fortement d’une année à l’autre : il est donné comme repère et ne sert pas au repérage des enjeux. France métropolitaine.'
                    % d['millesimes'].get('rp'), nb, base)
        if (E1.get('com_avant') or {}).get(com) is not None and nb['COM'] is not None and base.get('COM'):
            d['precarite_annees'] = {E1['annee_avant']: [E1['com_avant'][com], round(100.0 * E1['com_avant'][com] / base['COM'], 1)], E1['annee']: [nb['COM'], round(val['COM'], 1)]}
    E2 = essai('LOVAC', lambda: lovac(t))
    if E2:
        L, lv = E2
        cat.ajouter('vacance_2ans', 'logement', 'Logements privés vacants depuis plus de 2 ans', '% du parc privé', 1, 'LOVAC', L['edition'],
                    par_niveau(lambda v: 100.0 * lv[v][0] / lv[v][2] if lv.get(v) and lv[v][0] is not None and lv[v][2] else None),
                    'Édition %s : situation au 1er janvier %d, rapportée au parc privé de l’édition %s. Non diffusé quand moins de 11 logements sont concernés.'
                    % (L['edition'], int(L['edition']) - 1, L['parc']),
                    {v: lv[v][0] for v in lv if lv[v]}, {v: lv[v][2] for v in lv if lv[v]})

    # --- Emploi : trajets domicile-travail
    def _nav():
        from . import melodi
        return melodi.Jeu('NAV', t)
    N = essai('NAV', _nav)
    if N:
        tot = par_niveau(lambda v: N.valeur(v, TRANS='_T', WORK_AREA='_T'))
        ici = par_niveau(lambda v: N.valeur(v, TRANS='_T', WORK_AREA='10'))
        aut = par_niveau(lambda v: N.valeur(v, TRANS='5', WORK_AREA='_T'))
        cat.ajouter('travail_commune', 'insertion', 'Actifs travaillant dans leur commune', '% des actifs occupés', 0, 'NAV', N.derniere(),
                    par_niveau(lambda v: 100.0 * ici[v] / tot[v] if tot.get(v) and ici.get(v) is not None else None),
                    'Personnes de 15 ans ou plus ayant un emploi et travaillant dans la commune où elles habitent.', ici, tot)
        cat.ajouter('trajet_voiture', 'insertion', 'Actifs allant travailler en voiture', '% des actifs occupés', 0, 'NAV', N.derniere(),
                    par_niveau(lambda v: 100.0 * aut[v] / tot[v] if tot.get(v) and aut.get(v) is not None else None),
                    'Personnes ayant un emploi dont le mode de transport principal est la voiture, le camion ou la fourgonnette : repère de dépendance à la voiture pour travailler.', aut, tot)

    # --- Le CCAS lui-même : existence et comptes
    from . import ccas as _ccas
    K = essai('CCAS', lambda: _ccas.lire_ccas(t))
    if K:
        d['ccas'] = K

    # --- Santé : professionnels (RPPS)
    R = essai('RPPS', _rpps)
    if R:
        def somme_rpps(v, cle):  # personnes distinctes ; l'intercommunalité somme les communes
            if v == 'FR':
                return float(R['france'].get(cle, 0))
            if v == 'DEP':
                return float(R['departements'].get(t['DEP']['code'], {}).get(cle, 0))
            return _somme(R['communes'], nv[v], cle)
        for cle, lib in (('mg', 'Médecins généralistes'), ('inf', 'Infirmiers libéraux'), ('kine', 'Masseurs-kinésithérapeutes libéraux'),
                         ('dent', 'Chirurgiens-dentistes libéraux'), ('sf', 'Sages-femmes libérales'), ('ortho', 'Orthophonistes libéraux'), ('psy', 'Psychologues libéraux')):
            nb = par_niveau(lambda v: somme_rpps(v, cle))
            cat.ajouter('ps_' + cle, 'sante', '%s exerçant sur place' % lib, 'pour 10 000 habitants', 0, 'RPPS', 'décembre 2026',
                        par_niveau(lambda v: 10000.0 * nb[v] / pop[v] if pop.get(v) else None),
                        'Professionnels ayant un lieu d’exercice dans le territoire (Annuaire Santé). %s' % (
                            'Médecins de médecine générale libéraux, ou salariés d’un centre ou d’une maison de santé.' if cle == 'mg' else 'Exercice libéral.'),
                        nb, pop)
        d['professionnels_commune'] = R['communes'].get(com, {})
    A = essai('AMELI', lambda: ameli_mg_60(t['DEP']['code']))
    if A:
        d['ameli_mg_60'] = A

    # --- Offre médico-sociale et sanitaire : FINESS
    F = essai('FINESS', _finess)
    if F:
        d['finess_commune'] = F['etablissements'].get(com, [])
        if t.get('EPCI'):
            d['finess_epci'] = collections.Counter(e['theme'] for c in t['EPCI']['communes'] if c != com for e in F['etablissements'].get(c, []))
        pl = F['places']

        def places(v, cle):
            codes = nv[v]
            if codes is None:
                return float(sum(x.get(cle, 0) for x in pl.values()))
            return _somme(pl, codes, cle)
        for cle, lib, defi in (('hebergement_pa', 'Places d’hébergement pour personnes âgées (EHPAD, résidences autonomie)', 'Places installées en hébergement permanent (FINESS).'),
                               ('ssiad_pa', 'Places de soins infirmiers à domicile pour personnes âgées (SSIAD)', 'Places installées des services de soins infirmiers à domicile (FINESS).')):
            nb = par_niveau(lambda v: places(v, cle))
            cat.ajouter(cle, 'age', lib, 'pour 100 personnes de 80 ans ou plus', 0, 'FINESS', 'mai 2026',
                        par_niveau(lambda v: 100.0 * nb[v] / num80[v] if num80.get(v) else None),
                        defi + ' Les établissements accueillent au-delà de leur commune : à lire à l’échelle de l’intercommunalité.', nb, num80)

    # --- Offre d'insertion : data·inclusion
    I = essai('INCL', _inclusion)
    if I:
        serv = I.get(com, [])
        d['inclusion_commune'] = serv
        nb = par_niveau(lambda v: float(len(I.get(com, []))) if v == 'COM' else float(sum(len(I.get(c, [])) for c in (nv[v] or []))) if nv[v] else float(sum(len(x) for x in I.values())))
        cat.ajouter('services_inclusion', 'services', 'Services d’insertion et d’accès aux droits recensés', 'pour 10 000 habitants', 0, 'INCL', 'décembre 2026',
                    par_niveau(lambda v: 10000.0 * nb[v] / pop[v] if pop.get(v) else None),
                    'Services recensés par data·inclusion (France Travail, Dora, médiation numérique, Mon enfant, Ma boussole aidants…). '
                    'Le recensement dépend de ce que les structures ont déclaré.', nb, pop)

    # --- Univers solidarites.data.gouv.fr
    Q = essai('CAFQ', lambda: caf_quartiers(t))
    if Q:
        d['quartiers'] = Q
    Dp = essai('ISD', lambda: isd(t['DEP']['code']))
    if Dp:
        d['isd'] = Dp
    E = essai('EHPAD', _ehpad_prix)
    if E and F:
        lst = []
        for c in (t['EPCI']['communes'] if t.get('EPCI') else [com]):
            for e in F['etablissements'].get(c, []):
                if e['code_cat'] == '500' and e.get('finess') in E['ehpad']:
                    p = E['ehpad'][e['finess']]
                    lst.append({'nom': e['nom'], 'commune': c, 'prix': p['prix'], 'aide_sociale': p['aide_sociale']})
        d['ehpad_prix'] = sorted(lst, key=lambda x: (x['commune'] != com, x['prix'] or 999))
    for k in ('ISD', 'CAFQ', 'EHPAD'):
        if d.get({'ISD': 'isd', 'CAFQ': 'quartiers', 'EHPAD': 'ehpad_prix'}[k]):
            d['sources'][k] = SOURCES[k]

    # --- Intégration
    nouveaux = {i['id'] for i in cat.liste}
    # Deux mesures du même phénomène ne comptent qu'une fois dans le repérage :
    # - vacance : celle de plus de 2 ans (LOVAC) remplace la vacance totale du recensement ;
    # - bâti ancien ou énergivore : les étiquettes F et G priment ; l'ancienneté ne sert que s'il y a trop peu de diagnostics.
    dpe_ok = any(i['id'] == 'dpe_fg' and (i['denominateur'].get('COM') or 0) >= 100 for i in cat.liste)
    for i in d['indicateurs']:
        if i['id'] == 'vacance':
            i['sens'] = 0 if 'vacance_2ans' in nouveaux else 1
        if i['id'] == 'log_avant1971':
            i['sens'] = 0 if dpe_ok else 1
    d['indicateurs'] = [i for i in d['indicateurs'] if i['id'] not in nouveaux and i['id'] != 'medecins_10000'] + cat.liste
    d['sources'].update({k: v for k, v in SOURCES.items() if any(i['source'] == k for i in cat.liste) or k in ('FINESS', 'INCL', 'AMELI') or (k in ('CCAS', 'SIRENE') and d.get('ccas'))})
    if not any(c == 'handicap' for c, _ in d['themes']):
        th = [list(x) for x in d['themes']]
        pos = next((k for k, (c, _) in enumerate(th) if c == 'age'), len(th) - 1) + 1
        th.insert(pos, ['handicap', 'Handicap'])
        d['themes'] = th
    d['millesimes'].update({'dares': (D or {}).get('date'), 'ssmsi': (S or {}).get('annee'), 'finess': 'mai 2026', 'rpps': 'décembre 2026',
                             'lovac': E2[0]['edition'] if E2 else None, 'nav': N.derniere() if N else None, 'precarite': E1['annee'] if E1 else None,
                             'ccas': ' à '.join(sorted({min(_x), max(_x)})) if (_x := _ccas.annees(d)) else None})
    journal('Sources complémentaires : %d indicateurs ajoutés%s.' % (len(cat.liste), (' (indisponibles : %s)' % ', '.join(k for k in err if k in SOURCES or k == 'CAFTX')) if err else ''))
    return d


# ---------------------------------------------------------------- univers solidarites.data.gouv.fr
# CAF à l'IRIS et au QPV, indicateurs sociaux départementaux (DREES), prix des EHPAD (CNSA)
DREES = 'https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/%s/exports/csv'
ISD = {  # jeu DREES -> [(id indicateur, libellé court, unité, facteur)]
    '639_personnes-agees': [
        ('pa_part_benef_apa_dom_75p', 'Bénéficiaires de l’APA à domicile parmi les 75 ans ou plus', '%', 100),
        ('pa_part_benef_apa_etab_75p', 'Bénéficiaires de l’APA en établissement parmi les 75 ans ou plus', '%', 100),
        ('pa_tx_equip_heberg_1000_75p', 'Places d’hébergement pour personnes âgées pour 1 000 personnes de 75 ans ou plus', '', 1),
        ('pa_tx_equip_ssiad_spasad_1000_75p', 'Places de soins infirmiers à domicile pour 1 000 personnes de 75 ans ou plus', '', 1)],
    '627_personnes-en-situation-de-handicap': [
        ('ph_tx_benef_pch_actp_1000hab', 'Bénéficiaires de la PCH ou de l’ACTP pour 1 000 habitants', '', 1),
        ('ph_part_benef_aah_20_64_new', 'Allocataires de l’AAH parmi les 20-64 ans', '%', 100),
        ('ph_adultes_tx_equip_heberg_1000_20_59', 'Places d’hébergement pour adultes handicapés pour 1 000 personnes de 20 à 59 ans', '', 1),
        ('ph_enfants_tx_equip_sessad_1000_m20', 'Places de SESSAD pour 1 000 jeunes de moins de 20 ans', '', 1)],
    '596_enfance-et-jeunesse-en-danger': [
        ('ase_tx_mesures_0_20', 'Mesures d’aide sociale à l’enfance parmi les 0-20 ans', '%', 100),
        ('ase_tx_mesures_placement_0_20', 'Enfants confiés à l’aide sociale à l’enfance parmi les 0-20 ans', '%', 100),
        ('fam_part_enf_ss_act_occ', 'Enfants vivant dans une famille sans actif occupé', '%', 100)],
    '631_insertion-sociale-et-minima-sociaux': [
        ('ms_tx_alloc_minima_15_64_new', 'Allocataires de minima sociaux parmi les 15-64 ans', '%', 100),
        ('ms_tx_benef_cmuc_css', 'Bénéficiaires de la complémentaire santé solidaire gratuite', '%', 100),
        ('cont_part_jeunes_non_inseres_18_25', 'Jeunes de 18 à 25 ans ni en emploi ni en formation', '%', 100),
        ('ms_tx_alloc_asv_aspa_60p', 'Allocataires du minimum vieillesse parmi les 60 ans ou plus', '%', 100),
        ('lgmt_part_dossiers_surendet_energie', 'Dossiers de surendettement avec impayés d’énergie', '%', 100)],
}
SOURCES.update({
    'ISD': {'nom': 'DREES, indicateurs sociaux départementaux (univers solidarites.data.gouv.fr)', 'url': 'https://solidarites.data.gouv.fr/', 'licence': 'Licence ouverte Etalab 2.0'},
    'CAFQ': {'nom': 'CNAF, allocataires par IRIS et par quartier prioritaire', 'url': 'https://data.caf.fr/', 'licence': 'Licence ouverte Etalab 2.0'},
    'EHPAD': {'nom': 'CNSA, prix d’hébergement et tarifs dépendance des EHPAD', 'url': 'https://www.data.gouv.fr/datasets/prix-hebergement-et-tarifs-dependance-des-ehpad-donnees-brutes', 'licence': 'Licence ouverte Etalab 2.0'},
})


def _isd():
    def construire():
        out = {}
        for jeu, inds in ISD.items():
            req = urllib.request.Request(DREES % jeu + '?delimiter=%3B', headers={'User-Agent': AGENT})
            with urllib.request.urlopen(req, timeout=600) as r:
                data = r.read()
            if data[:2] == b'\x1f\x8b':
                data = gzip.decompress(data)
            ids = {i[0] for i in inds}
            for l in csv.DictReader(io.StringIO(data.decode('utf-8-sig')), delimiter=';'):
                if l['id_indicateur'] not in ids:
                    continue
                cle = l['code_dep']
                if cle == 'NA' or not cle:
                    cle = {'France métropolitaine et DROM': 'FR', 'France entière hors Mayotte': 'FR2', 'France métropolitaine': 'FR3'}.get(l['lib_reg'])
                    if not cle:
                        continue
                try:
                    v = float(l['value'])
                except ValueError:
                    continue
                cur = out.setdefault(l['id_indicateur'], {}).get(cle)
                if not cur or l['annee'] > cur[0]:
                    out[l['id_indicateur']][cle] = (l['annee'], v)
        return out
    return _resume('isd2', construire)


def isd(dep):
    """Repères départementaux : [{libellé, unité, année, DEP, FR}]."""
    tab = _isd()
    alias = {'67': '6AE', '68': '6AE', '69': '69D', '2A': '2A', '2B': '2B'}
    out = []
    for jeu, inds in ISD.items():
        for i, lib, u, f in inds:
            t = tab.get(i) or {}
            d = t.get(dep) or t.get(alias.get(dep, ''))
            fr = t.get('FR') or t.get('FR2') or t.get('FR3')
            if d:
                out.append({'id': i, 'libelle': lib, 'unite': u, 'annee': d[0], 'DEP': round(d[1] * f, 2), 'FR': round(fr[1] * f, 2) if fr else None})
    return out


def caf_quartiers(t):
    """Allocataires par IRIS (communes découpées) et par quartier prioritaire de la commune."""
    com = t['COM']['code']
    out = {}
    for cle, jeu, champ_id, champ_nom in (('iris', 's_ben_iris_f', 'numirisd', 'nomiris'), ('qpv', 's_ben_qpv_f', 'numqp24', 'nomqpv')):
        p = {'where': 'numcomdo="%s"' % com, 'order_by': 'dtreffre desc', 'limit': 100,
             'select': 'dtreffre,%s,%s,indfoy_ndur,indfoy_rsa,indfoy_ppa,indfoy_ndural,indfoy_asf,indfoy_af' % (champ_id, champ_nom)}
        try:
            rows = _json(CAF % jeu, p)['results']
        except Exception:
            rows = []
        if not rows:
            continue
        der = rows[0]['dtreffre']
        qf = {}
        try:
            jq = jeu.replace('s_ben_', 'ndur_s_qf_400_')
            for r in _json(CAF % jq, {'where': 'numcomdo="%s" AND dtreffre=date\'%s\'' % (com, der[:10]), 'limit': 100,
                                      'select': '%s,qf_400,indfoy_ndur' % champ_id})['results']:
                q = qf.setdefault(r[champ_id], {'bas': 0, 'tot': 0})
                q['tot'] += r['indfoy_ndur'] or 0
                if r['qf_400'] == 'Moins de 400 euros':
                    q['bas'] += r['indfoy_ndur'] or 0
        except Exception:
            pass
        lst = []
        for r in rows:
            if r['dtreffre'] != der:
                continue
            a = r['indfoy_ndur'] or 0
            q = qf.get(r[champ_id]) or {}
            lst.append({'code': r[champ_id], 'nom': (r[champ_nom] or r[champ_id]).title() if (r[champ_nom] or '').isupper() else (r[champ_nom] or r[champ_id]),
                        'allocataires': a, 'rsa': r['indfoy_rsa'], 'ppa': r['indfoy_ppa'], 'al': r['indfoy_ndural'], 'asf': r['indfoy_asf'],
                        'part_rsa': round(100.0 * (r['indfoy_rsa'] or 0) / a, 1) if a >= 20 else None,
                        'part_bas_revenus': round(100.0 * q['bas'] / q['tot'], 1) if q.get('tot', 0) >= 20 else None})
        if cle == 'iris' and len(lst) < 2:
            continue
        out[cle] = {'date': der[:7], 'zones': sorted(lst, key=lambda x: -(x['part_bas_revenus'] or 0))}
    return out


def _ehpad_prix():
    def construire():
        info = _json('https://www.data.gouv.fr/api/1/datasets/5fc113baffccb502d3fe204e/', {})
        res = sorted((r for r in info['resources'] if r['format'] == 'csv' and 'prix' in r['title'].lower()), key=lambda r: r.get('last_modified') or '')
        out = {}
        for ressource in res:  # du plus ancien au plus récent : la dernière mise à jour l'emporte
            req = urllib.request.Request(ressource['url'], headers={'User-Agent': AGENT})
            with urllib.request.urlopen(req, timeout=300) as r:
                texte = r.read().decode('utf-8-sig', errors='replace')
            for l in csv.DictReader(io.StringIO(texte), delimiter=';'):
                def f(k):
                    try:
                        return float((l.get(k) or '').replace(',', '.'))
                    except ValueError:
                        return None
                prix = f('prixHebPermCs') or f('prixHebPermCsa')
                if prix:
                    out[l['finessEt']] = {'prix': prix, 'aide_sociale': bool(l.get('prixHebPermCsa'))}
        res = res[::-1]
        return {'titre': res[0]['title'], 'ehpad': out}
    return _resume('ehpad_prix2', construire)
