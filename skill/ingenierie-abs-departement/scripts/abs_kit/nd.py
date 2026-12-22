"""Pourquoi une valeur est « n.d. » (non disponible) : toujours une raison, jamais un « n.d. » muet.

Chaque raison vient de la règle de diffusion publiée par le producteur de la donnée ou du calcul lui-même.
Si le module ne connaît pas la cause, il le dit (`INCONNUE`) : ne jamais inventer un motif.
"""
from . import format as F

DEFINITION = 'n.d. : non disponible. La raison est toujours indiquée sous le tableau.'
INCONNUE = 'valeur absente du fichier de la source, qui n’en donne pas la raison'

# Filosofi 2023 : en dessous du département, l'Insee ne diffuse que la médiane et le taux de pauvreté.
FILO_DEPARTEMENT = ('d1', 'interdecile', 'part_prestations', 'part_minima', 'part_pensions')


def nettoyer(d):
    """Retire les indicateurs que la source ne publie ni pour la commune ni pour l'intercommunalité ; garde leur liste."""
    ote = [i for i in d['indicateurs'] if i['id'] in FILO_DEPARTEMENT and i['valeurs'].get('COM') is None and i['valeurs'].get('EPCI') is None]
    if ote:
        d['non_publies'] = [i['libelle'] for i in ote]
        d['indicateurs'] = [i for i in d['indicateurs'] if i not in ote]
    return d


def phrase_non_publies(d):
    l = d.get('non_publies') or []
    if not l:
        return ''
    return ('Non repris dans ce kit, car l’Insee ne les publie plus en dessous du département (Filosofi %s) : %s.'
            % (d['millesimes'].get('filosofi') or '', ' ; '.join(x[0].lower() + x[1:] for x in l)))


def raison(d, ind, niveau):
    """Raison pour laquelle la valeur manque à ce niveau (COM, EPCI, DEP, FR)."""
    if niveau == 'COM' and d['territoires']['COM'].get('type') == 'EPCI':
        niveau = 'EPCI'  # l'analyse porte sur une intercommunalité
    i, src = ind['id'], ind['source']
    num = (ind.get('numerateur') or {}).get(niveau)
    den = (ind.get('denominateur') or {}).get(niveau)
    pop = next((x['valeurs'].get('COM') for x in d['indicateurs'] if x['id'] == 'pop'), None)
    if niveau in ('COM', 'EPCI', 'DEP') and ind['valeurs'].get('DEP') is None and ind['valeurs'].get('FR') is not None:
        if src == 'PREC':
            return 'le fichier ne couvre que la France métropolitaine'
        return 'la source ne publie pas ce chiffre pour ce département'
    if niveau == 'COM':
        if i == 'taux_pauvrete':
            return 'l’Insee ne le publie qu’à partir de 2 000 personnes, et s’il y a au moins 11 ménages pauvres et 11 ménages non pauvres'
        if i == 'niveau_vie_median':
            return 'l’Insee ne publie aucun revenu en dessous de 100 personnes'
        if src == 'FILO':
            return 'l’Insee ne le publie pas en dessous du département'
        if i == 'accueil_jeune_enfant':
            return 'la CAF ne le publie que pour les communes de plus de 10 000 habitants'
        if i == 'vif':
            return ('le ministère de l’Intérieur ne publie le chiffre que si plus de 5 faits sont enregistrés trois années de suite, '
                    'ou aucun fait trois années de suite ; l’absence de chiffre ne veut donc pas dire zéro')
        if i == 'vacance_2ans':
            if num is not None:
                return ('%s logements sont vacants depuis plus de 2 ans, mais le nombre total de logements privés est couvert par le secret statistique : '
                        'la part ne peut pas être calculée' % F.nombre(num))
            return 'secret statistique : le nombre n’est pas publié quand il est inférieur à 11 logements'
        if ind['type'] == 'evolution' and den == 0:
            return 'aucun cas à la date de départ : une évolution en % ne se calcule pas à partir de zéro'
        if src in ('CAF', 'CAFTX', 'CAFQ'):
            return 'le fichier de la CAF ne donne aucune valeur pour la commune, sans préciser si elle est nulle ou trop faible (les effectifs y sont arrondis à 5)'
        if i in ('defm_abc', 'defm_jeunes', 'defm_seniors', 'evol_defm') and not num:
            return 'moins de 5 inscrits : les effectifs du fichier de la DARES sont arrondis à 5'
        if i == 'dpe_fg':
            return 'aucun diagnostic énergétique enregistré dans la commune'
        if den == 0:
            return 'le calcul rapporterait un nombre à zéro'
    if niveau == 'EPCI':
        if i == 'pop_legale':
            return 'sans objet, car ce chiffre se lit commune par commune (seuil de 1 500 habitants)'
        if i == 'vif':
            return 'total impossible, car le chiffre de plusieurs communes n’est pas publié'
        if i == 'vacance_2ans':
            return 'secret statistique : les communes au chiffre masqué représentent plus de 10 % des logements privés'
        if i == 'ips_ecoles':
            return 'aucune école publique avec un indice publié dans les autres communes'
        if src == 'FILO':
            return 'non publié par l’Insee à cette échelle'
    return INCONNUE


NOMS = {'COM': 'commune', 'EPCI': 'intercommunalité', 'DEP': 'département', 'FR': 'France'}


def manquants(d, inds, niveaux=('COM', 'EPCI', 'DEP', 'FR')):
    """[(indicateur, niveau, raison)] pour les valeurs absentes de ces indicateurs."""
    niv = [n for n in niveaux if n != 'EPCI' or d['territoires'].get('EPCI')]
    return [(i, n, raison(d, i, n)) for i in inds for n in niv if i['valeurs'].get(n) is None]


def notes(d, inds, niveaux=('COM', 'EPCI', 'DEP', 'FR')):
    """Une phrase par indicateur : « Taux de pauvreté (commune) : l'Insee ne le publie qu'à partir de… »"""
    out = {}
    for i, n, r in manquants(d, inds, niveaux):
        out.setdefault(i['id'], (i['libelle'], []))[1].append((n, r))
    art = {'COM': 'pour la commune', 'EPCI': 'pour l’intercommunalité', 'DEP': 'pour le département', 'FR': 'pour la France'}
    return ['%s (%s) : %s.' % (lib, NOMS[l[0][0]], l[0][1]) if len(l) == 1 else
            '%s : %s.' % (lib, ' ; '.join('%s, %s' % (art[n], r) for n, r in l)) for lib, l in out.values()]


def cellule(d, ind):
    """Texte pour un tableur : raisons des valeurs absentes de la ligne."""
    return ' ; '.join('%s : %s' % (NOMS[n], r) for _, n, r in manquants(d, [ind]))
