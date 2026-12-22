"""Cartes par thème : la commune parmi ses voisines (contours geo.api.gouv.fr, une valeur par commune).

Une carte ne sert qu'à se situer. Classes : quintiles des communes du département, une seule teinte
(plus foncé = valeur plus forte), hachures pour les valeurs non disponibles, raison écrite sous la carte.
"""
import base64
import json
import math
import os

from . import format as F
from . import melodi, autres
from . import ouvertes as O
from .reseau import CACHE, lire_json
from .visuels import _t, svg, couper, largeur_texte, BLEU, TURQ, ROSE, TXT, GRIS

RAMPE = ['#EDF4E3', '#C3DDB4', '#84BD98', '#3C8C85', '#155064']
CARTES = {  # thème -> (clé, titre, unité, décimales, source, raison du n.d., phrase de sens)
    'demo': ('evol_pop', 'Évolution de la population par an, 2017-2023', '%', 1, 'Insee, recensements 2017 et 2023', 'donnée absente'),
    'menages': ('menages_seuls', 'Ménages d’une seule personne', '%', 0, 'Insee, recensement 2023', 'moins de 50 ménages'),
    'revenus': ('median', 'Niveau de vie médian, par mois', '€', 0, 'Insee, Filosofi 2023', 'moins de 100 habitants'),
    'insertion': ('defm', 'Inscrits à France Travail pour 100 habitants', '', 1, 'DARES, fin 2025', 'moins de 5 inscrits'),
    'logement': ('vac2', 'Logements privés vides depuis plus de 2 ans', '%', 1, 'LOVAC, édition 2026', 'secret statistique'),
    'enfance': ('jeunes', 'Habitants de moins de 20 ans', '%', 0, 'Insee, recensement 2023', 'donnée absente'),
    'age': ('p80', 'Habitants de 80 ans ou plus', '%', 1, 'Insee, recensement 2023', 'donnée absente'),
    'handicap': ('aah', 'Habitants couverts par l’allocation aux adultes handicapés', '%', 0, 'CNAF, décembre 2025', 'absent du fichier de la CAF'),
    'sante': ('apl', 'Consultations de généraliste accessibles par an et par habitant', '', 1, 'DREES, 2024', 'donnée absente'),
    'services': ('serv', 'Services d’insertion et d’accès aux droits recensés', '', 0, 'data·inclusion, décembre 2026', 'aucun'),
}
_MEM = {}


def _melodi(jeu, codes, params):
    out = []
    for k in range(0, len(codes), 40):
        d = lire_json(melodi.API + '/data/' + melodi.JEUX[jeu], [('GEO', 'COM-' + c) for c in codes[k:k + 40]] + params + [('maxResult', 10000)])
        for o in d.get('observations', []):
            v = (o.get('measures', {}).get('OBS_VALUE_NIVEAU') or {}).get('value')
            out.append((o['dimensions']['GEO'].split('-')[-1], o['dimensions'], v))
    return out


def donnees(dep):
    """Contours et valeurs de toutes les communes du département (mis en cache)."""
    if dep in _MEM:
        return _MEM[dep]
    chemin = os.path.join(CACHE, 'cartes_%s.json' % dep)
    if os.path.exists(chemin):
        with open(chemin, encoding='utf-8') as f:
            _MEM[dep] = json.load(f)
        return _MEM[dep]
    g = lire_json('https://geo.api.gouv.fr/departements/%s/communes' % dep, {'fields': 'nom,code,codeEpci,population', 'format': 'geojson', 'geometry': 'contour'})
    com = {}
    for f in g['features']:
        geo = f['geometry']
        polys = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        com[f['properties']['code']] = {'nom': f['properties']['nom'], 'epci': f['properties'].get('codeEpci'), 'pop': f['properties'].get('population') or 0,
                                        'poly': [[[round(x, 4), round(y, 4)] for x, y in p[0]] for p in polys], 'v': {}}
    codes = sorted(com)

    def essai(f):
        try:
            f()
        except Exception:
            pass

    def ages():
        P = {}
        for c, dm, v in _melodi('POP', codes, [('SEX', '_T'), ('RP_MEASURE', 'POP')] + [('AGE', a) for a in ('_T', 'Y_LT20', 'Y_GE80')]):
            P[(c, dm['TIME_PERIOD'], dm['AGE'])] = v
        per = sorted({k[1] for k in P})
        for c in codes:
            t, a = P.get((c, per[-1], '_T')), P.get((c, per[-2], '_T'))
            if t and a:
                com[c]['v']['evol_pop'] = round(((t / a) ** (1 / (int(per[-1]) - int(per[-2]))) - 1) * 100, 3)
            for cle, ag in (('jeunes', 'Y_LT20'), ('p80', 'Y_GE80')):
                if t and P.get((c, per[-1], ag)) is not None:
                    com[c]['v'][cle] = round(100 * P[(c, per[-1], ag)] / t, 2)

    def seuls():
        M = {}
        for c, dm, v in _melodi('MENC', codes, [('PCS', '_T'), ('OCS', 'DW_MAIN'), ('RP_MEASURE', 'DWELLINGS'), ('TPH', '_T'), ('TPH', '11')]):
            M[(c, dm['TIME_PERIOD'], dm['TPH'])] = v
        der = max(k[1] for k in M)
        for c in codes:
            t, s = M.get((c, der, '_T')), M.get((c, der, '11'))
            if t and t >= 50 and s is not None:
                com[c]['v']['menages_seuls'] = round(100 * s / t, 2)

    def revenus():
        for c, dm, v in _melodi('FILO', codes, [('FILOSOFI_MEASURE', 'MED_SL')]):
            if v is not None:
                com[c]['v']['median'] = round(v / 12)

    def emploi():
        der = O._json(O.DARES, {'select': 'date', 'where': 'categorie="ABC"', 'order_by': 'date desc', 'limit': 1})['results'][0]['date']
        off = 0
        while True:
            r = O._json(O.DARES, {'select': 'code_commune, nombre_de_demandeurs_d_emploi', 'limit': 100, 'offset': off,
                                  'where': 'categorie="ABC" AND sexe="Total" AND tranche_d_age="Total" AND code_departement="%s" AND date="%s"' % (dep, der)})['results']
            for x in r:
                c, n = x['code_commune'], x['nombre_de_demandeurs_d_emploi']
                if c in com and com[c]['pop'] and (n or 0) >= 5:
                    com[c]['v']['defm'] = round(100.0 * n / com[c]['pop'], 2)
            off += 100
            if len(r) < 100:
                break

    def vacance():
        L = O._lovac()['com']
        for c in codes:
            x = L.get(c)
            if x and x[0] is not None and x[2]:
                com[c]['v']['vac2'] = round(100.0 * x[0] / x[2], 2)

    def apl():
        A = autres._apl_table('mg')['communes']
        for c in codes:
            if c in A:
                com[c]['v']['apl'] = round(A[c][0], 2)

    def aah():
        off = 0
        der = O._json(O.CAF % 'txcouv_pl_com', {'select': 'max(dtreffre) as m', 'limit': 1})['results'][0]['m'][:10]
        while True:
            r = O._json(O.CAF % 'txcouv_pl_com', {'select': 'numcomdo,txcouv_aah', 'limit': 100, 'offset': off, 'where': 'startswith(numcomdo,"%s") AND dtreffre=date\'%s\'' % (dep, der)})['results']
            for x in r:
                if x['numcomdo'] in com and x['txcouv_aah'] is not None:
                    com[x['numcomdo']]['v']['aah'] = x['txcouv_aah']
            off += 100
            if len(r) < 100:
                break

    def services():
        I = O._inclusion()
        for c in codes:
            com[c]['v']['serv'] = len(I.get(c, []))
    for f in (ages, seuls, revenus, emploi, vacance, apl, aah, services):
        essai(f)
    with open(chemin, 'w', encoding='utf-8') as f:
        json.dump(com, f, ensure_ascii=False)
    _MEM[dep] = com
    return com


def _quintiles(vals):
    v = sorted(vals)
    return [v[min(len(v) - 1, int(len(v) * q))] for q in (.2, .4, .6, .8)]


def _fmt(v, dec, u, signe=False):
    s = F.nombre(v, dec)
    if signe and v > 0:
        s = '+' + s
    return s + ('\xa0' + u if u else '')


def _logo(chemin):
    if not chemin or not os.path.exists(chemin):
        return None
    from PIL import Image
    with Image.open(chemin) as im:
        w, h = im.size
    with open(chemin, 'rb') as f:
        return w, h, base64.b64encode(f.read()).decode()


def carte_theme(d, theme, largeur=440, hauteur=500, logo=None, auteur=None):
    """Carte SVG du thème ; None si les contours ou les valeurs manquent."""
    try:
        com = donnees(d['territoires']['DEP']['code'])
    except Exception:
        return None
    if theme not in CARTES:
        return None
    cle, titre, u, dec, source, motif = CARTES[theme]
    vals = [c['v'][cle] for c in com.values() if cle in c['v']]
    if len(vals) < 5:
        return None
    ici = d['territoires']['COM']['code']
    ep = (d['territoires'].get('EPCI') or {}).get('code')
    groupe = [c for c in com if ep and com[c]['epci'] == ep] or [ici]
    pts = [q for c in groupe for p in com[c]['poly'] for q in p]
    k = math.cos(math.radians(sum(q[1] for q in pts) / len(pts)))
    x1, x2 = min(q[0] for q in pts) * k, max(q[0] for q in pts) * k
    y1, y2 = min(q[1] for q in pts), max(q[1] for q in pts)
    haut_t, bas_t = 28 + (18 if len(couper(titre, 15, largeur - 4, True, 2)) > 1 else 0), 0
    H = hauteur - 28
    m = 0.05
    ech = min(largeur / ((x2 - x1) * (1 + 2 * m)), H / ((y2 - y1) * (1 + 2 * m)))
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    X = lambda x: (x * k - cx) * ech + largeur / 2
    Y = lambda y: haut_t + H / 2 - (y - cy) * ech
    symboles = cle == 'serv'
    entier = cle == 'aah'  # taux publié à l'unité : classes 0, 1, 2, 3 et 4 ou plus
    q = [0, 1, 2, 3] if entier else _quintiles(vals)

    def coul(c):
        v = com[c]['v'].get(cle)
        if symboles:
            return '#F3F5F8' if c in groupe else '#FAFBFC'
        if v is None:
            return 'url(#nd)'
        return RAMPE[sum(1 for s in q if v > s)]
    p = ['<defs><pattern id="nd" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#fff"/><path d="M0 0v8" stroke="#B6BECB" stroke-width="3"/></pattern>'
         '<clipPath id="cadre"><rect x="0" y="%d" width="%d" height="%d"/></clipPath></defs>' % (haut_t, largeur, H)]
    y = 0
    for l in couper(titre, 15, largeur - 4, True, 2):
        y += 18
        p.append(_t(0, y, l, 15, TXT, True))
    p.append('<g clip-path="url(#cadre)">')
    chem = {}
    for c, o in com.items():
        bx = [X(a[0]) for r in o['poly'] for a in r]
        by = [Y(a[1]) for r in o['poly'] for a in r]
        if max(bx) < 0 or min(bx) > largeur or max(by) < haut_t or min(by) > haut_t + H:
            continue
        chem[c] = ''.join('M' + 'L'.join('%.1f %.1f' % (X(a[0]), Y(a[1])) for a in r[::2] + r[:1]) + 'Z' for r in o['poly'])
        p.append('<path d="%s" fill="%s" stroke="#fff" stroke-width="1.2"%s/>' % (chem[c], coul(c), '' if c in groupe else ' opacity=".55"'))
    nd_vu = any(cle not in com[c]['v'] for c in chem)
    # limite de l'intercommunalité : contour épais dessiné sous un second aplat
    p.append('<g>' + ''.join('<path d="%s" fill="none" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (chem[c], '#56616D') for c in groupe if c in chem) + '</g>')
    p.append(''.join('<path d="%s" fill="%s" stroke="#fff" stroke-width="1.2" stroke-linejoin="round"/>' % (chem[c], coul(c)) for c in groupe if c in chem))
    p.append('<path d="%s" fill="none" stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (chem[ici], ROSE))

    def centre(c):
        r = max(com[c]['poly'], key=len)
        a = sx = sy = 0
        for (xa, ya), (xb, yb) in zip(r, r[1:] + r[:1]):
            w = xa * yb - xb * ya
            a += w
            sx += (xa + xb) * w
            sy += (ya + yb) * w
        return (X(sx / (3 * a)), Y(sy / (3 * a))) if a else (X(r[0][0]), Y(r[0][1]))
    if symboles:
        vmax = max([com[c]['v'].get(cle, 0) for c in chem] + [1])
        for c in sorted(chem, key=lambda c: -com[c]['v'].get(cle, 0)):
            n = com[c]['v'].get(cle, 0)
            if n:
                x, y = centre(c)
                r = 6 + 22 * math.sqrt(n / vmax)
                p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".85" stroke="#fff" stroke-width="1.500"/>' % (x, y, r, BLEU if c == ici else TURQ))
                if r > 11 or c == ici:
                    p.append(_t(x, y + 5, str(n), 14, '#fff' if c == ici and r > 9 else TXT, True, 'middle'))
    # noms : la commune, puis les plus peuplées de l'intercommunalité sans chevauchement
    poses = []

    def nommer(c, taille, gras, coulr):
        x, y = centre(c)
        if symboles:
            y += 14 + 22 * math.sqrt(com[c]['v'].get(cle, 0) / vmax)
        w = largeur_texte(com[c]['nom'], taille, gras) / 2 + 4
        x = min(max(x, w), largeur - w)
        b = (x - w, y - taille, x + w, y + 5)
        if c != ici and any(not (b[2] < a[0] or b[0] > a[2] or b[3] < a[1] or b[1] > a[3]) for a in poses):
            return
        if not (haut_t + 4 < b[1] and b[3] < haut_t + H - 4):
            return
        poses.append(b)
        p.append('<text x="%.1f" y="%.1f" font-size="%s" text-anchor="middle" font-weight="%s" stroke="#fff" stroke-width="4" stroke-linejoin="round" fill="#fff">%s</text>' % (x, y, taille, 700 if gras else 400, com[c]['nom'].replace('&', '&amp;')))
        p.append(_t(x, y, com[c]['nom'], taille, coulr, gras, 'middle'))
    # nord et échelle réservent leur place
    poses += [(largeur - 44, haut_t, largeur, haut_t + 62), (0, haut_t + H - 34, 150, haut_t + H)]
    nommer(ici, 17, True, BLEU)
    for c in sorted([c for c in groupe if c != ici], key=lambda c: -com[c]['pop'])[:9]:
        nommer(c, 12.5, False, TXT)
    km = 1 / 111.32 * ech
    lg = next((n for n in (20, 10, 5, 2, 1) if n * km < largeur * .22), 1)
    yb = haut_t + H - 12
    p.append('<rect x="4" y="%d" width="%.1f" height="30" fill="#fff" opacity=".85"/><path d="M10 %dv6h%.1fv-6" fill="none" stroke="%s" stroke-width="2"/>' % (yb - 24, lg * km + 14, yb - 6, lg * km, TXT) + _t(10 + lg * km / 2, yb - 9, '%d km' % lg, 12, TXT, False, 'middle'))
    p.append('<rect x="%d" y="%d" width="34" height="52" fill="#fff" opacity=".85"/><path d="M%d %dl9 24-9-6-9 6z" fill="%s"/>' % (largeur - 40, haut_t + 4, largeur - 23, haut_t + 8, BLEU) + _t(largeur - 23, haut_t + 50, 'N', 13, BLEU, True, 'middle'))
    p.append('</g><rect x=".75" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#AEB6C3" stroke-width="1.500"/>' % (haut_t, largeur - 1.5, H))
    # légende
    y = haut_t + H + 20
    dispo = largeur - (150 if logo else 0)
    if symboles:
        p.append('<circle cx="10" cy="%.1f" r="8" fill="%s"/>' % (y - 5, TURQ) + _t(26, y, 'Nombre de services recensés dans la commune', 13, GRIS))
    else:
        bornes = [min(vals)] + q + [max(vals)]
        w = (largeur - (64 if nd_vu else 0)) / 5.0
        sg = cle == 'evol_pop'
        for i, c in enumerate(RAMPE):
            p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="12" fill="%s" stroke="#fff"/>' % (i * w, y - 12, w, c))
        for i, l in enumerate(('0', '1', '2', '3', '4\xa0% ou plus') if entier else ()):
            p.append(_t((i + .5) * w, y + 15, l, 12.5, TXT, False, 'middle'))
        for i in range(1, 5) if not entier else ():
            p.append(_t(i * w, y + 15, _fmt(bornes[i], dec, u if i == 4 else '', sg), 12.5, TXT, False, 'middle'))
        if not entier:
            p.append(_t(0, y + 15, 'moins', 12.5, GRIS) + _t(5 * w, y + 15, 'plus', 12.5, GRIS, False, 'end'))
        if nd_vu:
            p.append('<rect x="%.1f" y="%.1f" width="22" height="12" fill="url(#nd)" stroke="#B6BECB"/>' % (5 * w + 14, y - 12) + _t(5 * w + 42, y - 1, 'n.d.', 12.5, TXT))
    p.append('<path d="M%.1f %.1fh22" stroke="%s" stroke-width="4"/>' % (0, y + 32, ROSE) + _t(28, y + 36, d['territoires']['COM']['nom'], 12.5, TXT) +
             ('<path d="M%.1f %.1fh22" stroke="#56616D" stroke-width="4"/>' % (40 + largeur_texte(d['territoires']['COM']['nom'], 12.5) + 10, y + 32) + _t(78 + largeur_texte(d['territoires']['COM']['nom'], 12.5), y + 36, 'limite de l’intercommunalité', 12.5, TXT) if ep else ''))
    note = 'Source : %s. %s%sCommunes hors du département non représentées. Projection : équirectangulaire locale (WGS 84). %s' % (
        source, ('n.d. : %s. ' % motif) if nd_vu and not symboles else '', '' if entier else 'Classes : cinq groupes égaux de communes du département. ', auteur or '')
    if symboles:
        note = 'Source : %s. Communes hors du département non représentées. Projection : équirectangulaire locale (WGS 84). %s' % (source, auteur or '')
    yy = y + 54
    L = _logo(logo)
    lw = 92 if L else 0
    for l in couper(note, 10.5, largeur - lw - 14, False, 6):
        p.append(_t(0, yy, l, 10.5, GRIS))
        yy += 12.5
    if L:
        h = lw * L[1] / L[0]
        p.append('<image x="%.1f" y="%.1f" width="%d" height="%.1f" xlink:href="data:image/png;base64,%s"/>' % (largeur - lw, y + 44, lw, h, L[2]))
        yy = max(yy, y + 44 + h + 8)
    return svg(largeur, int(max(yy, y + 60)), ''.join(p), '%s : %s et les communes voisines' % (titre, d['territoires']['COM']['nom']))

