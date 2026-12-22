"""Mise en forme française des nombres et des valeurs d'indicateurs."""
ESP = '\u202f'   # espace fine insécable (milliers)
INS = '\u00a0'   # espace insécable (avant l'unité)


def nombre(v, dec=0):
    if v is None:
        return 'n.d.'
    s = '{:,.{d}f}'.format(float(v), d=dec).replace(',', ESP).replace('.', ',')
    if dec and s.endswith(',' + '0' * dec) and False:
        s = s[:-(dec + 1)]
    return s


def decimales(ind):
    if ind.get('note') == 'arrondi':
        return 0
    u = ind['unite']
    if ind['type'] == 'nombre':
        return 0
    if u.startswith('€'):
        return 0
    if ind['id'].startswith('apl_') and ind['id'] != 'apl_mg':
        return 0
    if ind['id'] == 'apl_mg' or u == 'rapport':
        return 1 if u == 'rapport' else 2
    return 1


def valeur(ind, v, unite=True, court=False):
    """« 26,0 % », « 21 740 € par an », « 9,3 pour 100 ménages »…"""
    if v is None:
        return 'n.d.'
    d = decimales(ind)
    if abs(v) < 0.5 * 10 ** (-d):
        v = 0.0
    s = nombre(v, d)
    if ind['type'] == 'evolution':
        s = ('+' if v > 0 else '') + s
    if not unite:
        return s
    u = unite_courte(ind) if court else ind['unite']
    if u.startswith('%'):
        return s + INS + u
    if u.startswith('€'):
        return s + INS + u
    if u in ('‰',):
        return s + INS + u
    if ind['type'] == 'nombre' or not u or u in ('indice', 'rapport'):
        return s
    return s + INS + u


def unite_courte(ind):
    u = ind['unite']
    if u.startswith('%'):
        return '%'
    if u.startswith('€'):
        return '€'
    if u.startswith('pour 100 ') or u.startswith('pour 1 000 ') or u.startswith('pour 10 000 '):
        return ''
    if u.startswith('ETP pour'):
        return ''
    if u.startswith('consultations'):
        return ''
    return u


# ---------------------------------------------------------------- grammaire des lieux
VOYELLES = 'AEIOUYÀÂÄÉÈÊËÎÏÔÖÙÛÜŒÆ'


def _elide(nom):
    """Vrai si « de » devient « d’ » (H muet : Hé…, Hy…, Her…, Hab… ; les autres H sont aspirés)."""
    return bool(nom) and (nom[0].upper() in VOYELLES or nom[:2] in ('Hé', 'Hy', 'Hè') or nom[:3] in ('Her', 'Hes', 'Hab', 'Hiè', 'Hir'))


def _interco(nom):
    return nom.split(' ')[0] in ('CC', 'CA', 'CU')


def a_(nom):
    """« à Gien », « au Malesherbois », « aux Bordes », « dans la CC des Loges »."""
    if _interco(nom):
        return 'dans la ' + nom
    if 'Métropole' in nom or nom.startswith('Metropole'):
        return 'dans ' + ('la ' if nom.startswith('Métropole') else '') + nom
    return 'au ' + nom[3:] if nom.startswith('Le ') else 'aux ' + nom[4:] if nom.startswith('Les ') else 'à ' + nom


def de_(nom):
    """« de Gien », « d’Amilly », « du Malesherbois », « des Bordes », « de la CC des Loges »."""
    if _interco(nom) or nom.startswith('Métropole'):
        return 'de la ' + nom
    return 'du ' + nom[3:] if nom.startswith('Le ') else 'des ' + nom[4:] if nom.startswith('Les ') else ('d’' if _elide(nom) else 'de ') + nom


FEMININS = ('Charente Charente-Maritime Corrèze Corse-du-Sud Haute-Corse Côte-d\'Or Creuse Dordogne Drôme Gironde Loire Loire-Atlantique Lozère Manche Marne Mayenne '
            'Meurthe-et-Moselle Meuse Moselle Nièvre Sarthe Savoie Seine-Maritime Seine-et-Marne Seine-Saint-Denis Somme Vendée Vienne').split()
PLURIELS = ('Alpes-de-Haute-Provence Hautes-Alpes Alpes-Maritimes Ardennes Bouches-du-Rhône Côtes-d\'Armor Deux-Sèvres Landes Pyrénées-Atlantiques Pyrénées-Orientales '
            'Hautes-Pyrénées Vosges Yvelines Hauts-de-Seine').split()


def dans_dep(nom):
    """« dans le Loiret », « dans l’Ain », « dans la Vienne », « dans les Landes », « à Paris »."""
    n = (nom or '').replace('’', "'")
    if n in ('Paris', 'La Réunion', 'Mayotte'):
        return 'à ' + n
    if n in ('Guadeloupe', 'Martinique', 'Guyane'):
        return 'en ' + n
    if n in PLURIELS:
        return 'dans les ' + nom
    if n in FEMININS or n.startswith('Haute-'):
        return 'dans la ' + nom
    return ('dans l’' if _elide(n) else 'dans le ') + nom if n else 'dans le département'


def maj(s):
    return s[:1].upper() + s[1:]
