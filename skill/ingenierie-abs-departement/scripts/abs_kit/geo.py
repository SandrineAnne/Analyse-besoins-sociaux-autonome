"""Identification de la commune et de ses territoires de comparaison (geo.api.gouv.fr)."""
import unicodedata

from .reseau import lire_json, ErreurSource

API = 'https://geo.api.gouv.fr'


def _norm(s):
    s = unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    return ''.join(c if c.isalnum() else ' ' for c in s).split()


def chercher(nom, departement=None):
    """Renvoie les communes dont le nom correspond (liste de dict code/nom/département/population)."""
    params = {'nom': nom, 'fields': 'code,nom,codeDepartement,population', 'boost': 'population', 'limit': 15}
    if departement:
        params['codeDepartement'] = departement
    res = lire_json(API + '/communes', params)
    cible = _norm(nom)
    exact = [r for r in res if _norm(r['nom']) == cible]
    return exact or res


def territoire(insee):
    """Commune, intercommunalité, département et région, avec la liste des communes de l'EPCI."""
    c = lire_json(API + '/communes/' + insee, {
        'fields': 'code,nom,codesPostaux,population,surface,centre,codeEpci,epci,codeDepartement,departement,codeRegion,region'})
    if not c or 'code' not in c:
        raise ErreurSource('Commune %s introuvable dans geo.api.gouv.fr' % insee)
    t = {
        'COM': {'code': c['code'], 'nom': c['nom'], 'population_geo': c.get('population'),
                'surface_ha': c.get('surface'), 'centre': (c.get('centre') or {}).get('coordinates'),
                'codes_postaux': c.get('codesPostaux', [])},
        'DEP': {'code': c['codeDepartement'], 'nom': (c.get('departement') or {}).get('nom')},
        'REG': {'code': c.get('codeRegion'), 'nom': (c.get('region') or {}).get('nom')},
        'FR': {'code': 'F', 'nom': 'France'},
    }
    if c.get('codeEpci'):
        membres = lire_json(API + '/epcis/%s/communes' % c['codeEpci'], {'fields': 'code,nom,population'})
        t['EPCI'] = {'code': c['codeEpci'], 'nom': (c.get('epci') or {}).get('nom'),
                     'communes': sorted([m['code'] for m in membres]),
                     'population_geo': sum(m.get('population') or 0 for m in membres)}
    else:
        t['EPCI'] = None
    dep = lire_json(API + '/departements/%s/communes' % c['codeDepartement'], {'fields': 'code,nom,population,codeEpci'})
    t['DEP']['communes'] = sorted([m['code'] for m in dep])
    t['DEP']['population_geo'] = sum(m.get('population') or 0 for m in dep)
    return t


def communes_departement(dep):
    return lire_json(API + '/departements/%s/communes' % dep, {'fields': 'code,nom,population,codeEpci'})
