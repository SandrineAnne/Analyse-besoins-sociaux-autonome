"""Contrôle de la rédaction : chaque nombre écrit doit exister dans les données collectées."""
import re

from . import format as F

# Nombres « de cadre » autorisés sans correspondance dans les données.
AUTORISES = {'1500', '1 500', '2026', '2027', '2028', '2032', '31', '123', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '60', '100', '400', '0', '25', '15', '20', '65', '75', '79', '80', '64', '24', '50', '1971', '100 000', '10 000', '1 000'}


def _formes(v):
    out = set()
    if v is None:
        return out
    for dec in (0, 1, 2):
        s = F.nombre(v, dec).replace(F.ESP, ' ')
        out.add(s)
        out.add(s.replace(' ', ''))
        if dec:
            out.add(F.nombre(-v if v < 0 else v, dec).replace(F.ESP, ' '))
    return out


def references(d):
    ok = set(AUTORISES)
    for ind in d['indicateurs']:
        for dico in (ind['valeurs'], ind.get('numerateur') or {}, ind.get('denominateur') or {}):
            for v in dico.values():
                ok |= _formes(v)
                if v is not None:
                    ok |= _formes(abs(v))
        for e in (ind.get('ecart_dep'), ind.get('ecart_fr')):
            ok |= _formes(e)
        ok |= set(re.findall(r'\d+', str(ind.get('millesime') or '')))
    med = next((i for i in d['indicateurs'] if i['id'] == 'niveau_vie_median'), None)
    for v in ((med or {}).get('valeurs') or {}).values():
        ok |= _formes(v / 12 if v is not None else None)  # niveau de vie exprimé par mois
    for ind in d['indicateurs']:
        for v in ind['valeurs'].values():
            ok |= _formes(v * 10 if v is not None else None)  # « sur 1 000 »
    for n in (len(d.get('inclusion_commune') or []), len(d.get('finess_commune') or [])) + tuple((d.get('finess_epci') or {}).values()):
        ok.add(str(n))
    for e in (d.get('equipements') or {}).values():
        for v in e['valeurs'].values():
            ok |= _formes(v)
    for typ in ('ecoles', 'colleges'):
        for e in (d.get('ips') or {}).get(typ, []):
            ok |= _formes(e.get('ips'))
    for v in ((d.get('ips') or {}).get('reference') or {}).values():
        ok |= _formes(v)
    for v in (d.get('professionnels_commune') or {}).values():
        ok |= _formes(v)
    for niv in ('DEP', 'FR'):
        ok |= _formes(((d.get('ameli_mg_60') or {}).get(niv) or {}).get('part'))
    for p in (d.get('zonage_sante') or {}).get('professions', []):
        ok |= _formes(p.get('part_dep_penurie_max'))
    z = (d.get('analyse') or {}).get('zonage') or {}
    for k in ('n',):
        ok |= _formes(z.get(k))
    ok |= {str(len(z.get('autres') or []))}
    for v in (d.get('millesimes') or {}).values():
        ok |= set(re.findall(r'\d+', str(v or '')))
    for parts in ((d.get('ages') or {}).get('parts') or {}).values():
        for v in parts:
            ok |= _formes(v)
    return ok


def textes(r):
    out = []
    for k in ('resume', 'atouts'):
        out += [(k, s) for s in r.get(k, [])]
    for e in r.get('enjeux', []):
        out += [('enjeu', e.get('titre', ''))] + [('enjeu', c) for c in e.get('constats', [])]
    for c, th in (r.get('themes') or {}).items():
        out += [('theme ' + c, th.get('message', ''))] + [('theme ' + c, s) for s in th.get('commentaire', [])]
    return out


def verifier(d, r):
    ok = references(d)
    alertes = []
    for ou, s in textes(r):
        s2 = s.replace(F.ESP, ' ').replace(F.INS, ' ')
        for m in re.finditer(r'(?<![\w,])[-+]?\d{1,3}(?: \d{3})+(?:,\d+)?|(?<![\w,])[-+]?\d+(?:,\d+)?', s2):
            n = m.group(0).lstrip('+-')
            if n in ok or n.replace(' ', '') in ok:
                continue
            if re.match(r'^(19|20)\d\d$', n):
                continue
            alertes.append({'ou': ou, 'nombre': m.group(0), 'phrase': s[:180]})
    return alertes
