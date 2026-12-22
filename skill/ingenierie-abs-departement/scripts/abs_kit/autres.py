"""Autres sources ouvertes : DREES (accès aux soins), Éducation nationale (IPS), QPV, annuaire Service-public."""
import io
import json
import os

from .reseau import lire, lire_json, CACHE, ErreurSource

DREES = 'https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/530_l-accessibilite-potentielle-localisee-apl/attachments/'
APL_FICHIERS = {
    'mg': ('indicateur_d_apl_aux_medecins_generalistes_xlsx', 'médecins généralistes', 'consultations ou visites par an et par habitant'),
    'inf': ('indicateur_d_apl_aux_infirmiers_xlsx', 'infirmiers', 'ETP pour 100 000 habitants'),
    'kine': ('indicateur_d_apl_aux_kinesitherapeutes_xlsx', 'masseurs-kinésithérapeutes', 'ETP pour 100 000 habitants'),
    'dent': ('indicateur_d_apl_aux_chirurgiens_dentistes_xlsx', 'chirurgiens-dentistes', 'ETP pour 100 000 habitants'),
    'sf': ('indicateur_d_apl_aux_sages_femmes_xlsx', 'sages-femmes', 'ETP pour 100 000 femmes'),
}
EDU = 'https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/'
QPV = 'https://opendata.caissedesdepots.fr/api/explore/v2.1/catalog/datasets/quartiers-prioritaires-de-la-politique-de-la-ville-au-1er-janvier-2024/records'
ANNUAIRE = 'https://api-lannuaire.service-public.gouv.fr/api/explore/v2.1/catalog/datasets/api-lannuaire-administration/exports/json'


def _apl_table(cle):
    """{code commune: [apl, population standardisée]} pour la dernière année du fichier DREES (mis en cache)."""
    fichier = os.path.join(CACHE, 'apl_%s.json' % cle)
    if os.path.exists(fichier):
        with open(fichier, encoding='utf-8') as f:
            return json.load(f)
    import openpyxl
    data = lire(DREES + APL_FICHIERS[cle][0], binaire=True, delai=180)
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    feuilles = [n for n in wb.sheetnames if n.strip().upper().startswith('APL')]
    feuille = sorted(feuilles, key=lambda n: ''.join(c for c in n if c.isdigit()))[-1]
    annee = ''.join(c for c in feuille if c.isdigit())
    ws = wb[feuille]
    entete, out = None, {}
    for ligne in ws.iter_rows(values_only=True):
        if entete is None:
            if ligne and isinstance(ligne[0], str) and ligne[0].strip().lower().startswith('code commune'):
                entete = [str(x or '') for x in ligne]
                i_apl = next(i for i, h in enumerate(entete) if h.strip().upper().startswith('APL'))
                i_pop = next(i for i, h in enumerate(entete) if 'standardis' in h.lower())
            continue
        if not ligne or not ligne[0] or not isinstance(ligne[0], str) or len(ligne[0]) != 5:
            continue
        a, p = ligne[i_apl], ligne[i_pop]
        if isinstance(a, (int, float)) and isinstance(p, (int, float)):
            out[ligne[0]] = [a, p]
    res = {'annee': annee, 'communes': out}
    os.makedirs(CACHE, exist_ok=True)
    with open(fichier, 'w', encoding='utf-8') as f:
        json.dump(res, f)
    return res


def apl(territoires, cles=('mg', 'inf', 'kine', 'dent', 'sf')):
    """{cle: {'annee', 'valeurs': {COM, EPCI, DEP, FR}}} — moyennes pondérées par la population standardisée."""
    out = {}
    for cle in cles:
        try:
            t = _apl_table(cle)
        except Exception as e:  # source indisponible : on continue sans
            out[cle] = {'erreur': str(e)[:200]}
            continue
        com = t['communes']

        def moy(codes):
            num = den = 0.0
            for c in codes:
                v = com.get(c)
                if v:
                    num += v[0] * v[1]
                    den += v[1]
            return num / den if den else None
        val = {'COM': (com.get(territoires['COM']['code']) or [None])[0]}
        if territoires.get('EPCI'):
            val['EPCI'] = moy(territoires['EPCI']['communes'])
        val['DEP'] = moy(territoires['DEP']['communes'])
        val['FR'] = moy(com.keys())
        out[cle] = {'annee': t['annee'], 'valeurs': val, 'profession': APL_FICHIERS[cle][1], 'unite': APL_FICHIERS[cle][2]}
    return out


def ips(territoires):
    """Indice de position sociale des écoles et collèges de la commune (dernière rentrée publiée)."""
    com = territoires['COM']['code']
    res = {'ecoles': [], 'colleges': [], 'rentree': {}, 'reference': {}, 'reference_colleges': {}}
    for jeu, cle in (('fr-en-ips-ecoles-ap2022', 'ecoles'), ('fr-en-ips-colleges-ap2023', 'colleges')):
        try:
            d = lire_json(EDU + jeu + '/records', {'where': 'code_insee_de_la_commune = "%s"' % com,
                                                     'order_by': 'rentree_scolaire desc', 'limit': 100})
        except ErreurSource:
            continue
        lignes = d.get('results', [])
        if not lignes:
            continue
        derniere = lignes[0]['rentree_scolaire']
        res['rentree'][cle] = derniere
        for r in lignes:
            if r['rentree_scolaire'] != derniere:
                continue
            nom = r.get('nom_de_l_etablissement') or r.get('nom_de_l_etablissment') or ''
            try:
                v = float(r.get('ips'))
            except (TypeError, ValueError):
                v = None
            res[cle].append({'nom': nom.title(), 'secteur': r.get('secteur'), 'ips': v, 'effectifs': r.get('effectifs')})
            for k, n in (('ips_departemental', 'DEP'), ('ips_national', 'FR')):
                try:
                    res['reference' if cle == 'ecoles' else 'reference_colleges'][n] = float(r.get(k))
                except (TypeError, ValueError):
                    pass
        res[cle].sort(key=lambda x: (x['ips'] is None, x['ips'] or 0))
    # Moyenne simple des écoles publiques de l'intercommunalité, même calcul que pour la commune.
    if territoires.get('EPCI') and res['rentree'].get('ecoles'):
        vals, off = [], 0
        while True:
            r = lire_json(EDU + 'fr-en-ips-ecoles-ap2022/records', {
                'select': 'ips,secteur', 'limit': 100, 'offset': off, 'order_by': 'uai',
                'where': 'rentree_scolaire="%s" and code_insee_de_la_commune in (%s)' % (res['rentree']['ecoles'], ','.join('"%s"' % c for c in territoires['EPCI']['communes']))})['results']
            for x in r:
                try:
                    if str(x.get('secteur', '')).startswith('public'):
                        vals.append(float(x['ips']))
                except (TypeError, ValueError):
                    pass
            off += 100
            if len(r) < 100:
                break
        if vals:
            res['moyenne_epci'] = sum(vals) / len(vals)
    return res


def qpv(territoires):
    com = territoires['COM']['code']
    try:
        d = lire_json(QPV, {'where': 'code_insee_commune = "%s"' % com, 'limit': 50})
    except ErreurSource:
        return None
    return [{'code': r.get('code_quartier'), 'nom': r.get('nom_quartier')} for r in d.get('results', [])]


def annuaire(territoires):
    """CCAS de la commune et France services de la commune et de l'intercommunalité (annuaire Service-public)."""
    codes = territoires['EPCI']['communes'] if territoires.get('EPCI') else [territoires['COM']['code']]
    out = {'ccas': [], 'france_services': [], 'erreur': None}
    try:
        liste = ','.join('"%s"' % c for c in codes)
        d = lire_json(ANNUAIRE, {'where': 'code_insee_commune IN (%s) AND (pivot LIKE "ccas" OR pivot LIKE "cias" OR pivot LIKE "maison_france_service" OR pivot LIKE "france_services")' % liste,
                                 'select': 'nom,code_insee_commune,pivot,siret'})
    except ErreurSource as e:
        out['erreur'] = str(e)[:200]
        return out
    for r in d:
        p = r.get('pivot')
        try:
            p = json.loads(p) if isinstance(p, str) else p
        except ValueError:
            p = []
        types = [x.get('type_service_local') for x in (p or [])]
        ligne = {'nom': r.get('nom'), 'commune': r.get('code_insee_commune'), 'siret': r.get('siret')}
        if any(t in ('ccas', 'cias') for t in types):
            if r.get('code_insee_commune') == territoires['COM']['code'] or 'cias' in types:
                out['ccas'].append(dict(ligne, type='CIAS' if 'cias' in types else 'CCAS'))
        else:
            out['france_services'].append(ligne)
    return out


# --- Zonage réglementaire des professionnels de santé (arrêtés des ARS, DataSanté) ---
ZONAGE = 'https://www.data.gouv.fr/api/1/datasets/r/389fe816-1986-439a-9b81-035be6bb8bc3'
ZONAGE_PROFESSIONS = [  # (champ, libellé, catégories « pénurie la plus forte »)
    ('zmed', 'Médecins généralistes', ('1_ZIP',)),
    ('zide', 'Infirmiers', ('1_',)),
    ('zmk', 'Masseurs-kinésithérapeutes', ('1_',)),
    ('zsf', 'Sages-femmes', ('1_',)),
    ('zdent', 'Chirurgiens-dentistes', ('1_',)),
    ('zortho', 'Orthophonistes', ('1',)),
]
ZONAGE_LIBELLES = {
    '1_ZIP': 'zone d’intervention prioritaire (manque le plus fort)', '2_ZAC': 'zone d’action complémentaire',
    '1_Tres_sous_dotee': 'zone très sous-dotée', '1b_Sous_dense': 'zone sous-dense', '2_Sous_dotee': 'zone sous-dotée',
    '3_intermediaire': 'zone intermédiaire', '4_Tres_dotee': 'zone très dotée', '5_Sur_dotee': 'zone surdotée',
    '3_HZ': 'zone hors tension', '4_ZAR': 'zone d’appui régional', '5b_Non_prioritaire': 'zone non prioritaire', '3_Intermediaire': 'zone intermédiaire', 'NC': 'non classée',
}


def _zonage_table():
    """{code commune: ligne} pour la France entière (fichier DataSanté, mis en cache 30 jours)."""
    import csv
    fichier = os.path.join(CACHE, 'zonage_sante.json')
    if os.path.exists(fichier):
        with open(fichier, encoding='utf-8') as f:
            return json.load(f)
    texte = lire(ZONAGE, binaire=True, delai=180).decode('utf-8-sig')
    out = {}
    for l in csv.DictReader(io.StringIO(texte)):
        if l.get('niveau') != 'COM':
            continue
        pop = int(''.join(c for c in (l.get('pop') or '0') if c.isdigit()) or 0)
        out[l['com_code']] = {'pop': pop, 'date_maj': l.get('date_maj'),
                              **{z: [l.get(z + '_niveau') or '', l.get(z + '_date_arrete') or ''] for z, _, _ in ZONAGE_PROFESSIONS}}
    os.makedirs(CACHE, exist_ok=True)
    with open(fichier, 'w', encoding='utf-8') as f:
        json.dump(out, f)
    return out


def zonage_sante(territoires):
    """Classement de la commune dans les zonages des ARS et part de la population du département dans la catégorie la plus déficitaire."""
    tab = _zonage_table()
    code = territoires['COM']['code']
    ligne = tab.get(code)
    if not ligne:
        raise ErreurSource('commune absente du fichier de zonage')
    dep = territoires['COM']['code'][:2] if not code.startswith('97') else code[:3]
    dep_lignes = [v for k, v in tab.items() if k.startswith(dep)]
    pop_dep = sum(v['pop'] for v in dep_lignes) or 1
    prof = []
    for z, lib, pire in ZONAGE_PROFESSIONS:
        niv, date = ligne[z]
        part = round(100.0 * sum(v['pop'] for v in dep_lignes if v[z][0].startswith(pire)) / pop_dep)
        prof.append({'champ': z, 'profession': lib, 'niveau': niv, 'libelle': ZONAGE_LIBELLES.get(niv, niv or 'non renseigné'),
                     'date_arrete': date, 'penurie_max': niv.startswith(pire), 'part_dep_penurie_max': part,
                     'generale_dep': part >= 50})
    return {'date_maj': ligne.get('date_maj'), 'professions': prof}
