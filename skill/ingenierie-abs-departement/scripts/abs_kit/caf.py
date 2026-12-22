"""CNAF — data.caf.fr (Opendatasoft, sans clé) : allocataires et prestations par commune.

Les effectifs communaux sont arrondis par la CAF et les petits effectifs sont masqués
(secret statistique) : une valeur absente n'est pas un zéro. Les totaux EPCI, département
et France sont des sommes des communes diffusées.
"""
from .reseau import lire_json

API = 'https://data.caf.fr/api/explore/v2.1/catalog/datasets/'


def _ou_communes(niveau, territoires):
    if niveau == 'COM':
        return 'numcomdo = "%s"' % territoires['COM']['code']
    if niveau == 'EPCI':
        return 'numcomdo IN (%s)' % ','.join('"%s"' % c for c in territoires['EPCI']['communes'])
    if niveau == 'DEP':
        return 'startswith(numcomdo, "%s")' % territoires['DEP']['code']
    return None  # France : toutes les communes


def dates(jeu, territoires):
    d = lire_json(API + jeu + '/records', {'select': 'dtreffre', 'group_by': 'dtreffre', 'where': _ou_communes('COM', territoires), 'limit': 50})
    return sorted(str(r['dtreffre'])[:10] for r in d.get('results', []) if r.get('dtreffre'))


def sommes(jeu, champs, territoires, dtref, filtre=None, niveaux=('COM', 'EPCI', 'DEP', 'FR')):
    """{niveau: {champ: somme}} pour une date de référence (ex. 2024-12-01)."""
    out = {}
    for n in niveaux:
        if n == 'EPCI' and not territoires.get('EPCI'):
            continue
        ou = ["dtreffre = date'%s'" % dtref[:10]]
        w = _ou_communes(n, territoires)
        if w:
            ou.append(w)
        if filtre:
            ou.append(filtre)
        sel = ', '.join('sum(%s) as %s' % (c, c) for c in champs) + ', count(*) as n_lignes'
        d = lire_json(API + jeu + '/records', {'select': sel, 'where': ' and '.join(ou), 'limit': 1})
        r = (d.get('results') or [{}])[0]
        out[n] = {c: r.get(c) for c in champs}
        out[n]['_n'] = r.get('n_lignes')
    return out


def petite_enfance(territoires):
    """Taux de couverture d'accueil du jeune enfant (CAF, Onape) : commune, EPCI, département."""
    out, annee = {}, None
    com = territoires['COM']['code']
    d = lire_json(API + 'txcouv_pe_com/records', {'where': 'numcom = "%s"' % com, 'order_by': 'annee desc', 'limit': 1})
    if d.get('results'):
        r = d['results'][0]
        annee = r['annee']
        out['COM'] = {'tx': r.get('txcouv_com'), 'eaje': r.get('txcouv_eaje_com'), 'am': r.get('txcouv_am_ind_com')}
    if territoires.get('EPCI'):
        d = lire_json(API + 'txcouv_pe_epci/records', {'where': 'numepci = "%s"' % territoires['EPCI']['code'], 'order_by': 'annee desc', 'limit': 1})
        if d.get('results'):
            r = d['results'][0]
            out['EPCI'] = {'tx': r.get('txcouv_epci'), 'eaje': r.get('txcouv_eaje_epci'), 'am': r.get('txcouv_am_ind_epci')}
    d = lire_json(API + 'txcouv_pe_dep/records', {'where': 'numdep = "%s"' % territoires['DEP']['code'], 'order_by': 'annee desc', 'limit': 1})
    if d.get('results'):
        r = d['results'][0]
        annee = annee or r['annee']  # petite commune absente du fichier communal : l'année du département fait foi
        out['DEP'] = {'tx': r.get('txcouv_dep'), 'eaje': r.get('txcouv_eaje_dep'), 'am': r.get('txcouv_am_ind_dep')}
    try:
        d = lire_json(API + 'txcouv_pe_nat/records', {'order_by': 'annee desc', 'limit': 1})
        if d.get('results'):
            r = d['results'][0]
            out['FR'] = {'tx': r.get('txcouv_nat'), 'eaje': r.get('txcouv_eaje_nat'), 'am': r.get('txcouv_am_ind_nat')}
    except Exception:
        pass
    return out, annee
