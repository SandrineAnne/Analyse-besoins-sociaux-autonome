"""Le CCAS lui-même : existence (répertoire Sirene) et comptes (DGFiP, balances des établissements publics locaux).

- Existence : l'API Recherche d'entreprises donne, par commune, les établissements publics de nature
  juridique 7361 (CCAS) et 7367 (CIAS), avec leur état (actif ou fermé). Plus fiable que l'annuaire Service-public.
- Comptes : montants exacts du budget principal du CCAS, sur les trois derniers exercices publiés.
Ce sont des montants, pas des besoins : ils ne sont ni classés ni comparés entre communes.
"""
import re
import time
import unicodedata

from .reseau import lire_json

SIRENE = 'https://recherche-entreprises.api.gouv.fr/search'
BALANCES = 'https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/balances-comptables-des-etablissements-publics-locaux-depuis-2010/records'

# Comptes retenus. M57 : plan de comptes ; M14 (exercices anciens) : table de transposition officielle M14 CCAS -> M57
# (6561 -> 65133, 6562 -> 65134, 6568 -> 65138, 7474 -> 74741).
AIDES = {'M57': ('65133', '65134', '65138'), 'M14': ('6561', '6562', '6568')}
PERSONNEL = ('621', '631', '633', '64')
COMMUNE = ('7474', '75734', '757361')
RECEPTIONS = ('623', '6257')
ASSOCIATIONS = ('6574',)
HORS_FONCTIONNEMENT_REEL = ('68', '675', '676')

LIGNES = [  # clé, libellé, précision
    ('depenses', 'Dépenses de fonctionnement', 'hors amortissements et provisions'),
    ('aides', 'Aides versées aux personnes', 'comptes 65133, 65134 et 65138 : secours d’urgence, aides, autres secours'),
    ('personnel', 'Personnel', 'rémunérations, charges et personnel mis à disposition, net des remboursements'),
    ('receptions', 'Relations publiques, fêtes et réceptions', 'compte 623 : y figurent souvent le repas et les colis des aînés'),
    ('associations', 'Subventions aux associations', 'compte 6574'),
    ('commune', 'Participation de la commune', 'participations et subventions versées par la commune'),
]


def _sirene(params):
    for n in range(5):
        try:
            return lire_json(SIRENE, params, essais=1)
        except Exception:
            time.sleep(1.5 * (n + 1))
    return lire_json(SIRENE, params)


def repertoire(t):
    """{'actifs': [...], 'sections': [...], 'fermes': [...], 'cias': [...]} pour la commune et son intercommunalité."""
    out = {'actifs': [], 'sections': [], 'fermes': [], 'cias': []}
    r = _sirene({'code_commune': t['COM']['code'], 'nature_juridique': '7361', 'per_page': 25})
    for x in r.get('results', []):
        if x['siege'].get('commune') != t['COM']['code']:
            continue
        e = {'nom': x['nom_complet'], 'siren': x['siren'], 'creation': x.get('date_creation')}
        if x.get('etat_administratif') != 'A':
            out['fermes'].append(e)
        elif 'SECTION' in x['nom_complet'].upper() or _autre_commune(x['nom_complet'], t['COM']['nom']):
            out['sections'].append(e)
        else:
            out['actifs'].append(e)
    if t.get('EPCI'):
        r = _sirene({'departement': t['DEP']['code'], 'nature_juridique': '7367', 'per_page': 25})
        for x in r.get('results', []):
            if x.get('etat_administratif') == 'A' and x['siege'].get('epci') == t['EPCI']['code']:
                out['cias'].append({'nom': x['nom_complet'], 'siren': x['siren'], 'creation': x.get('date_creation')})
    return out


VIDE = set('CENTRE CTRE CTR COMMUNAL COMMUNALE COMMUN COM ACTION ACT SOCIALE SOCIAL SOC CCAS SECTION BUREAU AIDE'.split())


def _mots(s):
    s = unicodedata.normalize('NFD', s.upper())
    return {m for m in re.findall(r'[A-Z]+', ''.join(c for c in s if unicodedata.category(c) != 'Mn')) if len(m) > 3}


def _autre_commune(nom, commune):
    """Vrai si le nom du CCAS désigne un autre lieu (commune déléguée ou ancienne commune)."""
    lieu = _mots(nom) - VIDE
    com = _mots(commune)
    return bool(lieu) and bool(com) and not any(a.startswith(b[:5]) or b.startswith(a[:5]) for a in lieu for b in com)


def _prefixe(compte, prefixes):
    return any(compte.startswith(p) for p in prefixes)


def synthese(lignes, nomen):
    """Montants d'un exercice à partir des lignes de la balance (compte, sd, sc)."""
    aides = AIDES['M14' if nomen.upper().startswith('M14') else 'M57']
    s = {k: 0.0 for k, _, _ in LIGNES}
    for l in lignes:
        c, net = l['compte'], (l.get('sd') or 0) - (l.get('sc') or 0)
        if c[0] == '6':
            if not _prefixe(c, HORS_FONCTIONNEMENT_REEL):
                s['depenses'] += net
            if _prefixe(c, aides):
                s['aides'] += net
            if _prefixe(c, PERSONNEL):
                s['personnel'] += net
            if _prefixe(c, RECEPTIONS):
                s['receptions'] += net
            if _prefixe(c, ASSOCIATIONS):
                s['associations'] += net
        elif c[0] == '7' and _prefixe(c, COMMUNE):
            s['commune'] -= net
    return {k: round(v) for k, v in s.items()}


def comptes(siren, n_exercices=3):
    """{'exercices': {année: montants}, 'annexes': [noms], 'nomenclature': {...}} ; None si aucun compte."""
    der = int(str(lire_json(BALANCES, {'select': 'max(exer) as m', 'limit': 1})['results'][0]['m'])[:4])
    ou = 'siren="%s" and year(exer)>=%d' % (siren, der - n_exercices + 1)
    budgets = lire_json(BALANCES, {'select': 'exer,ident,lbudg,ctype,nomen,count(*) as n', 'group_by': 'exer,ident,lbudg,ctype,nomen',
                                   'where': ou, 'limit': 100})['results']
    if not budgets:
        return None
    out = {'dernier_exercice': der, 'exercices': {}, 'annexes': [], 'nomenclature': {}}
    for b in budgets:
        an = str(b['exer'])[:4]
        if int(b['ctype'] or 0) != 431:  # 431 : CCAS/CIAS ; autres types : établissements et services rattachés
            if b['lbudg'] not in out['annexes']:
                out['annexes'].append(b['lbudg'])
            continue
        rows, off = [], 0
        while True:
            r = lire_json(BALANCES, {'select': 'compte,sd,sc', 'where': 'ident="%s" and year(exer)=%s and ctype=%s' % (b['ident'], an, b['ctype']),
                                     'order_by': 'compte', 'limit': 100, 'offset': off})['results']
            rows += r
            off += 100
            if len(r) < 100:
                break
        s = synthese(rows, b['nomen'] or '')
        cur = out['exercices'].get(an)
        out['exercices'][an] = s if cur is None else {k: cur[k] + s[k] for k in s}
        out['nomenclature'][an] = b['nomen']
    return out if out['exercices'] else None


def lire_ccas(t):
    """Fiche d'identité du CCAS de la commune : statut, comptes, CIAS éventuel."""
    rep = repertoire(t)
    res = dict(rep, comptes=None, siren=None)
    for groupe in ('actifs', 'sections', 'fermes'):
        for e in rep[groupe]:
            c = comptes(e['siren'])
            if c and (groupe != 'fermes' or res['comptes'] is None):
                e['dernier_compte'] = max(c['exercices'])
                if res['comptes'] is None:
                    res['comptes'], res['siren'], res['comptes_de'] = c, e['siren'], e['nom']
    c = res['comptes']
    recent = bool(c) and str(c['dernier_exercice']) in c['exercices']
    res['statut'] = ('actif' if rep['actifs'] and recent else
                     'section' if rep['sections'] and not rep['actifs'] else
                     'sans_compte_recent' if rep['actifs'] else
                     'ferme' if rep['fermes'] else 'introuvable')
    return res


def annees(d):
    c = (d.get('ccas') or {}).get('comptes') or {}
    return sorted(c.get('exercices') or {})
