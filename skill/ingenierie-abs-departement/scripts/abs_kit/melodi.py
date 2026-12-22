"""Insee — API Melodi (sans clé) : recensement, Filosofi, BPE, état civil, populations légales.

Une observation Melodi porte toutes ses dimensions. Pour lire une valeur, on fixe les
dimensions utiles ; les autres sont prises à « _T » (total) quand ce total existe.
"""
from .reseau import lire_json

API = 'https://api.insee.fr/melodi'

JEUX = {
    'POP': 'DS_RP_POPULATION_PRINC',
    'MEN': 'DS_RP_MENAGES_PRINC',
    'MENC': 'DS_RP_MENAGES_COMP',
    'FAM': 'DS_RP_FAMILLE_COMP',
    'LOG': 'DS_RP_LOGEMENT_PRINC',
    'LOGC': 'DS_RP_LOGEMENT_COMP',
    'EMP': 'DS_RP_EMPLOI_LR_PRINC',
    'DIP': 'DS_RP_DIPLOMES_PRINC',
    'FILO': 'DS_FILOSOFI_CC',
    'POPREF': 'DS_POPULATIONS_REFERENCE',
    'NAIS': 'DS_ETAT_CIVIL_NAIS_COMMUNES',
    'DECES': 'DS_ETAT_CIVIL_DECES_COMMUNES',
    'BPE': 'DS_BPE',
    'NAV': 'DS_RP_NAVETTES_PRINC',
    'HIST': 'DS_POPULATIONS_HISTORIQUES',
}


def _plage(code):
    """Codes Melodi des territoires (préfixe millésime, ex. 2026-COM-45155) et modalités des dimensions."""
    r = lire_json(API + '/range/' + code, duree_cache_h=24 * 7)
    geo, dims = {}, {}
    for c in r.get('range', []):
        nom = c['concept']['code']
        if nom == 'GEO':
            for v in c.get('values', []):
                geo[(v['type']['code'], v['code'])] = v['id']
        else:
            dims[nom] = {v['code']: (v.get('label') or {}).get('fr', v['code']) for v in c.get('values', [])}
    return geo, dims


def ids_geo(jeu, territoires):
    """{niveau: id Melodi} pour COM, EPCI, DEP, FR (France entière, sinon métropole)."""
    geo, _ = _plage(JEUX[jeu])
    out = {}
    if territoires.get('COM'):
        out['COM'] = geo.get(('COM', territoires['COM']['code']))
    if territoires.get('EPCI'):
        out['EPCI'] = geo.get(('EPCI', territoires['EPCI']['code']))
    out['DEP'] = geo.get(('DEP', territoires['DEP']['code']))
    out['FR'] = geo.get(('FRANCE', 'F')) or geo.get(('FRANCE', 'FM'))
    return {k: v for k, v in out.items() if v}


def libelles(jeu):
    return _plage(JEUX[jeu])[1]


class Jeu:
    """Observations d'un jeu pour plusieurs territoires, avec lecture par dimensions."""

    def __init__(self, jeu, territoires, periodes=None):
        self.jeu, self.code = jeu, JEUX[jeu]
        self.ids = ids_geo(jeu, territoires)
        self.france_metro = self.ids.get('FR', '').endswith('FM')
        self.obs = []
        if not self.ids:
            return
        params = [('GEO', i) for i in self.ids.values()] + [('maxResult', 10000)]
        for p in periodes or []:
            params.append(('TIME_PERIOD', str(p)))
        page = 1
        while True:
            q = params + [('page', page)]
            d = lire_json(API + '/data/' + self.code, q)
            self.obs.extend(d.get('observations', []))
            nxt = (d.get('paging') or {}).get('next')
            if not nxt or not d.get('observations'):
                break
            page += 1
        self.dims = {}
        for o in self.obs:
            for k, v in o['dimensions'].items():
                self.dims.setdefault(k, set()).add(v)
        self.niveau_de = {v: k for k, v in self.ids.items()}
        self.index = {}
        for o in self.obs:
            dm = dict(o['dimensions'])
            g = self.niveau_de.get(dm.pop('GEO'))
            mes = o.get('measures') or {}
            val = (mes.get('OBS_VALUE_NIVEAU') or {}).get('value')
            attrs = o.get('attributes') or {}
            self.index.setdefault(g, []).append((dm, val, attrs))

    def periodes(self):
        return sorted(self.dims.get('TIME_PERIOD', []))

    def derniere(self):
        p = self.periodes()
        return p[-1] if p else None

    def valeur(self, niveau, **fixe):
        """Valeur unique correspondant aux dimensions fixées (None si absente ou confidentielle)."""
        lignes = self.index.get(niveau, [])
        if not lignes:
            return None
        fixe = {k: str(v) for k, v in fixe.items()}
        if 'TIME_PERIOD' not in fixe and self.derniere():
            fixe['TIME_PERIOD'] = self.derniere()
        cand = []
        for dm, val, attrs in lignes:
            ok = True
            for k, vals in self.dims.items():
                if k in ('TIME_PERIOD',) and k not in fixe:
                    continue
                if k in fixe:
                    if dm.get(k) != fixe[k]:
                        ok = False
                        break
                elif '_T' in vals and k in dm and dm[k] != '_T':
                    ok = False
                    break
            if ok:
                cand.append((dm, val, attrs))
        if not cand:
            # Dimensions « parentes » (ex. le domaine d'un équipement) : elles ne valent pas _T
            # mais sont fixées par la dimension choisie. On accepte une correspondance unique.
            cand = [(dm, val, attrs) for dm, val, attrs in lignes
                    if all(dm.get(k) == v for k, v in fixe.items())]
        if len(cand) != 1:
            return None
        dm, val, attrs = cand[0]
        if dm.get('CONF_STATUS') == 'C' or attrs.get('CONF_STATUS') == 'C':
            return None
        return val
