"""Identité visuelle des livrables : pictogrammes, illustration, graphiques et panneaux.

Tout est dessiné ici en SVG (dessins originaux), puis converti en PNG pour Word et PowerPoint.
Fond blanc, peu de couleurs : bleu foncé pour la commune et les titres, turquoise pour les accents,
rose saumon pour ce qui est à examiner. Jamais une information portée par la seule couleur.
"""
import hashlib
import html
import os
import shutil
import subprocess

from . import format as F
from . import clair as C
from .reseau import CACHE

from .marque import PRINCIPALE, ACCENT, ACCENT_FONCE  # noqa: E402

BLEU, TURQ, ROSE, JAUNE = '#' + PRINCIPALE, '#' + ACCENT, '#C1121C', '#FFC533'
TXT, GRIS, LIGNE, PALE = '#17202A', '#56616D', '#D9DDE2', '#F4F6F8'
BARRES = {'COM': BLEU, 'EPCI': TURQ, 'DEP': '#9AA5B8', 'FR': '#CBD2DD'}
e = html.escape
POLICE = "Arial, 'Liberation Sans', Helvetica, sans-serif"

ICONES = {  # dessins originaux, grille de 48, traits arrondis ; A = trait bleu, B = trait turquoise
    'demo': '<g class="B"><circle cx="11" cy="19" r="4.5"/><path d="M3 37c0-6 3.5-10 8-10 1.800 0 3.300.6 4.600 1.700"/><circle cx="37" cy="19" r="4.500"/><path d="M45 37c0-6-3.500-10-8-10-1.800 0-3.300.6-4.600 1.700"/></g><g class="A"><circle cx="24" cy="15" r="6"/><path d="M12.500 39c0-8.500 5-14 11.500-14s11.500 5.500 11.500 14z"/></g>',
    'menages': '<g class="A"><path d="M5 23 24 7l19 16"/><path d="M10 20v21h28V20"/></g><path class="B" d="M24 35.500c-5-3.400-7.500-6-7.500-9.200 0-2.300 1.700-4 3.800-4 1.500 0 2.900.8 3.700 2.300.8-1.500 2.200-2.300 3.700-2.300 2.100 0 3.800 1.700 3.800 4 0 3.200-2.500 5.800-7.500 9.200z"/>',
    'revenus': '<g class="A"><path d="M7 15h30a4 4 0 0 1 4 4v18a4 4 0 0 1-4 4H11a4 4 0 0 1-4-4z"/><path d="M7 15l22-8v8"/></g><g class="B"><path d="M41 24h-9a4.500 4.500 0 0 0 0 9h9"/><circle cx="32.500" cy="28.500" r=".8"/></g>',
    'insertion': '<g class="A"><rect x="5" y="15" width="38" height="25" rx="4"/><path d="M17 15v-3a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v3"/></g><g class="B"><path d="M5 25c6 3.500 12 5 19 5s13-1.500 19-5"/><path d="M24 27.500v5"/></g>',
    'logement': '<g class="A"><path d="M8 41V11l16-5v35"/><path d="M24 17h14v24"/><path d="M4 41h40"/></g><g class="B"><path d="M14 17h4M14 24h4M14 31h4M30 24h3M30 31h3"/></g>',
    'enfance': '<g class="A"><path d="M8 22h32a16 14 0 0 1-32 0z"/><path d="M24 22V8a14 14 0 0 1 14 14"/><path d="M8 22 4 13"/></g><g class="B"><circle cx="15" cy="40" r="3.500"/><circle cx="33" cy="40" r="3.500"/></g>',
    'age': '<g class="A"><circle cx="20" cy="10" r="5"/><path d="M20 15c-6 1-8 6-8 12v5h5l1 11"/><path d="M20 15c4 1 5 5 5.500 9l7 3"/><path d="M24 30l3 13"/></g><path class="B" d="M33 43V26c0-4 6-4 6 0"/>',
    'handicap': '<g class="A"><circle cx="19" cy="8" r="4"/><path d="M19 13v13h11l5 11h5"/><path d="M19 19h9"/></g><path class="B" d="M15 22a11.500 11.500 0 1 0 14 14"/>',
    'sante': '<path class="A" d="M24 41C12 33 5 26.500 5 18.500 5 12.500 9.500 8 15 8c3.800 0 7 2 9 5.500C26 10 29.200 8 33 8c5.500 0 10 4.500 10 10.500C43 26.500 36 33 24 41z"/><path class="B" d="M11 24h7l3-6 5 11 3-5h8"/>',
    'services': '<g class="A"><path d="M24 5v38"/><path d="M17 43h14"/><path d="M24 9h14l5 4.500-5 4.500H24"/></g><path class="B" d="M24 21H10l-5 4.500L10 30h14"/>',
    'question': '<path class="A" d="M6 9h26a3 3 0 0 1 3 3v14a3 3 0 0 1-3 3H18l-8 7v-7H6a3 3 0 0 1-3-3V12a3 3 0 0 1 3-3z"/><path class="B" d="M39 18h3a3 3 0 0 1 3 3v13a3 3 0 0 1-3 3h-2v6l-7-6h-9"/>',
    'piste': '<path class="A" d="M24 5a13 13 0 0 0-8 23c2 1.800 3 3.500 3 6h10c0-2.500 1-4.200 3-6A13 13 0 0 0 24 5z"/><path class="B" d="M19 39h10M21 43h6M24 34V23l-4-4M24 23l4-4"/>',
    'loupe': '<circle class="A" cx="20" cy="20" r="13"/><path class="A" d="M30 30l13 13"/><path class="B" d="M14 24v-4M20 24v-9M26 24v-6"/>',
    'calendrier': '<g class="A"><rect x="6" y="10" width="36" height="32" rx="4"/><path d="M15 5v9M33 5v9"/></g><path class="B" d="M6 20h36M17 31l5 5 10-10"/>',
    'crayon': '<path class="A" d="M8 40l2.500-10L32 8.500a4 4 0 0 1 5.600 0l2 2a4 4 0 0 1 0 5.600L18 37.500z"/><path class="B" d="M28 13l7 7M8 40l6-1.500"/>',
    'carte': '<path class="A" d="M5 12l12-5 14 5 12-5v29l-12 5-14-5-12 5z"/><path class="B" d="M17 7v29M31 12v29"/>',
    'partenaires': '<g class="A"><circle cx="24" cy="10" r="5"/><circle cx="9" cy="36" r="5"/><circle cx="39" cy="36" r="5"/></g><path class="B" d="M21 15l-9 16M27 15l9 16M15 37h18"/>',
}


def _style():
    return ('<style>.A,.A *{fill:none;stroke:%s;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}'
            '.B,.B *{fill:none;stroke:%s;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}</style>' % (BLEU, TURQ))


def icone_svg(nom, taille=48):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="%d" height="%d" aria-hidden="true">%s%s</svg>' % (taille, taille, _style(), ICONES[nom])


def _groupe_icone(nom, x, y, t):
    """Icône posée dans un dessin plus grand (styles portés par les attributs)."""
    g = ICONES[nom].replace('class="A"', 'fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"' % BLEU)
    g = g.replace('class="B"', 'fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"' % TURQ)
    return '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (x, y, t / 48.0, g)


def alleger(chemin):
    """Passe l'image en 256 couleurs : même rendu, fichiers deux à trois fois plus légers (envoi par courriel)."""
    from PIL import Image
    try:
        im = Image.open(chemin).convert('RGB').quantize(256, method=0, dither=0)
        im.save(chemin + '.part', 'PNG')
        if os.path.getsize(chemin + '.part') < os.path.getsize(chemin):
            os.replace(chemin + '.part', chemin)
        else:
            os.remove(chemin + '.part')
    except OSError:
        pass  # image gardée telle quelle


def png(svg, largeur=1400):
    """Convertit un SVG en PNG (mis en cache selon son contenu) et renvoie le chemin."""
    dos = os.path.join(CACHE, 'visuels')
    os.makedirs(dos, exist_ok=True)
    chemin = os.path.join(dos, hashlib.sha256((str(largeur) + svg).encode()).hexdigest()[:32] + '.png')
    if os.path.exists(chemin) and os.path.getsize(chemin) > 100:
        return chemin
    tmp = chemin[:-4] + '.%d.svg' % os.getpid()
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(svg)
    if shutil.which('rsvg-convert'):
        subprocess.run(['rsvg-convert', '-b', 'white', '-w', str(largeur), '-o', chemin + '.part', tmp], check=True, capture_output=True)
        os.replace(chemin + '.part', chemin)
    else:
        try:
            import cairosvg
        except ImportError:
            raise RuntimeError('Conversion des visuels impossible : installer librsvg (rsvg-convert) ou « pip install cairosvg ».')
        cairosvg.svg2png(url=tmp, write_to=chemin, output_width=largeur, background_color='white')
    os.remove(tmp)
    alleger(chemin)
    return chemin


def _t(x, y, s, taille=14, couleur=TXT, gras=False, ancre='start', italique=False):
    return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s"%s%s%s>%s</text>' % (
        x, y, taille, couleur, ' font-weight="700"' if gras else '', '' if ancre == 'start' else ' text-anchor="%s"' % ancre, ' font-style="italic"' if italique else '', e(str(s)))


def largeur_texte(s, taille, gras=False):
    n = sum({'i': .25, 'l': .25, 'j': .25, 't': .3, 'f': .3, 'r': .36, ' ': .28, '\u202f': .15, '\xa0': .28, '’': .2, ',': .28, '.': .28, 'm': .85, 'w': .75, 'M': .85, '%': .9, '€': .6, '+': .6, '-': .36}.get(c, .68 if c.isupper() else .56) for c in s)
    return n * taille * (1.06 if gras else 1.0)


def couper(s, taille, largeur, gras=False, maxi=9):
    out, cur = [], ''
    for m in s.split(' '):
        if cur and largeur_texte(cur + ' ' + m, taille, gras) > largeur:
            out.append(cur)
            cur = m
        else:
            cur = (cur + ' ' + m).strip()
    out.append(cur)
    return out[:maxi]


def svg(w, h, corps, etiquette=''):
    return '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 %d %d" width="%d" height="%d" font-family="%s" role="img" aria-label="%s">%s</svg>' % (
        w, h, w, h, POLICE.replace('"', "'"), e(etiquette), corps)


def _silhouette(coul, canne=False):
    return ('<circle cx="12" cy="9" r="8.500" fill="%s"/><path d="M0 40c0-12 4.500-20 12-20s12 8 12 20l-5 2v20H5V42z" fill="%s"/>%s'
            % (coul, coul, '<path d="M29 36v26M29 36c0-4-4-4-4 0" fill="none" stroke="%s" stroke-width="2.500" stroke-linecap="round"/>' % GRIS if canne else ''))


# ---------------------------------------------------------------- illustration de couverture
def illustration(avec_cadre=False):
    """Village de bord de Loire : dessin original au trait, réutilisé sur la couverture, la synthèse et la présentation."""
    p = []
    tb = 'fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"' % BLEU
    tt = 'fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"' % TURQ

    def maison(x, y, l, h, toit, porte=True, fen=1):
        s = '<path %s fill="#fff" d="M%d %dv%dh%dv%d"/>' % (tb.replace('fill="none" ', ''), x, y - h, h, l, -h)
        s += '<path %s d="M%d %dl%.1f %dl%.1f %d" />' % (tb, x - 8, y - h + 4, l / 2 + 8, -toit, l / 2 + 8, toit)
        if porte:
            s += '<path %s d="M%.1f %dv-26h16v26"/>' % (tt, x + l / 2 - 8, y)
        for k in range(fen):
            s += '<rect %s x="%.1f" y="%d" width="14" height="14" rx="1"/>' % (tt, x + 12 + k * (l - 38), y - h + 14)
        return s

    def arbre(x, y, r):
        return '<path %s d="M%d %dv%d"/><circle cx="%d" cy="%d" r="%d" fill="#FFF3D0" stroke="%s" stroke-width="4"/>' % (tb, x, y, -int(r * 1.2), x, y - int(r * 1.9), r, TURQ)

    def personne(x, y, h, coul, canne=False, fauteuil=False):
        if fauteuil:
            return _groupe_icone('handicap', x - 34, y - 72, 74)
        k = h / 62.0
        return '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (x - 12 * k, y - 62 * k, k, _silhouette(coul, canne))
    # coteaux et soleil
    p.append('<circle cx="1420" cy="96" r="44" fill="#FFF3D1" stroke="%s" stroke-width="4"/>' % JAUNE)
    p.append('<path d="M0 250C220 170 430 200 640 232S1080 150 1330 206s240 26 270 20" %s opacity=".55"/>' % tt)
    # village
    sol = 330
    p.append(arbre(70, sol, 30) + arbre(132, sol, 22))
    p.append(maison(190, sol, 96, 62, 40, fen=2))
    p.append(maison(310, sol, 84, 84, 36, fen=2))
    p.append('<path %s fill="#fff" d="M430 %dv-150h56v150"/><path %s d="M422 %dl36-86 36 86"/><path %s d="M458 %dv-20"/><circle %s cx="458" cy="%d" r="15"/><path %s d="M458 %dv-8M458 %dh6"/>' % (
        tb.replace('fill="none" ', ''), sol, tb, sol - 150, tb, sol - 236, tt, sol - 112, tt, sol - 112, sol - 112))
    p.append(maison(486, sol, 150, 74, 44, fen=0, porte=False) + ''.join('<path %s d="M%d %dv-22a9 9 0 0 1 18 0v22z"/>' % (tt, x, sol - 24) for x in (508, 552, 596)))
    p.append(arbre(676, sol, 26))
    p.append(maison(722, sol, 92, 58, 40, fen=2))
    p.append('<path %s fill="#fff" d="M850 %dv-118h170v118z"/><path %s d="M842 %dh186"/>' % (tb.replace('fill="none" ', ''), sol, tb, sol - 118))
    p.append(''.join('<rect %s x="%d" y="%d" width="22" height="24" rx="1"/>' % (tt, x, y) for x in (870, 924, 978) for y in (sol - 98, sol - 56)))
    p.append('<path %s d="M935 %dv-34M935 %dl30 10-30 10"/>' % (tb, sol - 118, sol - 152))
    p.append(arbre(1066, sol, 30))
    p.append(maison(1112, sol, 84, 66, 38, fen=2) + maison(1216, sol, 104, 54, 40, fen=2))
    p.append(arbre(1362, sol, 24) + arbre(1412, sol, 34))
    p.append(maison(1466, sol, 80, 58, 36, fen=2))
    p.append('<path %s d="M0 %dh1600"/>' % (tb, sol))
    # habitants
    b = 420
    for x, h, c, k in ((250, 74, BLEU, ''), (292, 48, TURQ, ''), (330, 70, BLEU, ''), (560, 72, BLEU, 'c'), (612, 70, BLEU, ''), (820, 72, BLEU, 'f'), (884, 74, BLEU, ''), (1090, 72, BLEU, ''), (1130, 44, TURQ, ''), (1164, 52, TURQ, ''), (1330, 72, BLEU, 'c'), (1390, 74, BLEU, '')):
        p.append(personne(x, b, h, c, canne=k == 'c', fauteuil=k == 'f'))
    # fleuve
    for y, o in ((452, 1), (470, .6), (488, .3)):
        p.append('<path %s opacity="%s" d="M0 %dc60-14 100-14 160 0s100 14 160 0 100-14 160 0 100 14 160 0 100-14 160 0 100 14 160 0 100-14 160 0 100 14 160 0 100-14 160 0 100 14 160 0"/>' % (tt, o, y))
    return svg(1600, 500, ''.join(p), 'Village au bord d’un fleuve avec ses habitants')


# ---------------------------------------------------------------- graphiques
def _nom_ajuste(nom, largeur, taille):
    """(texte, taille) : réduit la taille pour tenir, sinon « Commune »."""
    for t in (taille, taille - 1.5, taille - 3):
        if largeur_texte(nom, t, True) <= largeur:
            return nom, t
    return 'Commune', taille


def comparateur(d, inds, largeur=370):
    """Barres horizontales étiquetées : la commune ressort, les autres territoires servent de repère."""
    noms = [('COM', d['territoires']['COM']['nom'])] + ([('EPCI', 'Interco.')] if d['territoires'].get('EPCI') else []) + [('DEP', d['territoires']['DEP']['nom']), ('FR', 'France')]
    y, p = 2, []
    g = 112
    for i in inds:
        lib = TITRES_GRAPHE.get(i['id']) or i['libelle'] + ('' if i['unite'].startswith('%') and len(i['unite']) < 3 or i['type'] == 'indice' else ' (%s)' % i['unite'])
        for l in couper(lib, 15, largeur - 4, True, 3):
            y += 18
            p.append(_t(0, y, l, 15, TXT, True))
        y += 8
        vals = [i['valeurs'].get(n) for n, _ in noms]
        ref = [v for v in vals if v is not None]
        neg = min(ref + [0])
        etendue = (max(ref + [0]) - neg) or 1
        etiq = max(largeur_texte(C.valeur(i, v), 14, True) for v in ref) + 14
        dispo = largeur - g - etiq - (etiq if neg < 0 else 0)
        x0 = g + (etiq if neg < 0 else 0) + (-neg / etendue * dispo)
        for (n, nom), v in zip(noms, vals):
            nm, tl = _nom_ajuste(nom, g - 10, 14)
            p.append(_t(g - 8, y + 17, nm, tl, TXT if n == 'COM' else GRIS, n == 'COM', 'end'))
            if v is None:
                p.append(_t(x0 + 6, y + 17, 'n.d.', 14, GRIS))
            else:
                w = max(2, abs(v) / etendue * dispo)
                x = x0 if v >= 0 else x0 - w
                p.append('<rect x="%.1f" y="%d" width="%.1f" height="19" rx="3" fill="%s"/>' % (x, y + 2, w, BARRES[n]))
                p.append(_t(x + w + 6 if v >= 0 else x - 6, y + 17, C.valeur(i, v), 14, BLEU if n == 'COM' else GRIS, n == 'COM', 'start' if v >= 0 else 'end'))
            y += 24
        p.append('<path d="M%.1f %dv%d" stroke="%s" stroke-width="1.5"/>' % (x0, y - 24 * len(noms), 24 * len(noms) - 1, GRIS))
        y += 14
    return svg(largeur, y, ''.join(p), 'Comparaison de la commune avec l’intercommunalité, le département et la France')


TITRES_GRAPHE = {'defm_abc': 'Inscrits à France Travail (pour 100 personnes de 15-64 ans)', 'vif': 'Violences intrafamiliales enregistrées (pour 1 000 habitants)',
                 'accueil_jeune_enfant': 'Places d’accueil pour 100 enfants de moins de 3 ans', 'vacance_2ans': 'Logements privés vides depuis plus de 2 ans',
                 'alloc_qf400': 'Allocataires CAF à très bas revenus', 'dpe_fg': 'Diagnostics énergétiques classés F ou G',
                 'aeeh': 'Habitants couverts par l’allocation enfant handicapé', 'aah': 'Habitants couverts par l’allocation adulte handicapé',
                 'ips_ecoles': 'Indice social moyen des écoles publiques', 'sans_diplome': 'Personnes sans diplôme (15 ans ou plus, sorties de l’école)'}
AGES = [(TURQ, 'moins de 20 ans'), (BLEU, 'de 20 à 64 ans'), (JAUNE, 'de 65 à 79 ans'), (ROSE, '80 ans ou plus')]


def cent_habitants(d):
    """« Si la commune comptait 100 habitants » : un personnage par habitant, coloré selon l'âge."""
    ages = d.get('ages')
    if not ages or not ages['parts'].get('COM') or any(v is None for v in ages['parts']['COM']):
        return None
    parts = ages['parts']['COM']
    n = [int(v) for v in parts]
    for k in sorted(range(len(parts)), key=lambda k: n[k] - parts[k])[:100 - sum(n)]:
        n[k] += 1
    p, k = [], 0
    pas, haut = 47, 78
    ordre = [c for c, q in enumerate(n) for _ in range(q)]
    for c in ordre[:100]:
        x, y = 14 + (k % 25) * pas, 8 + (k // 25) * haut
        petit = .74 if c == 0 else 1
        col = AGES[c][0]
        p.append('<g transform="translate(%.1f %.1f) scale(%s)">%s</g>' % (x + (0 if petit == 1 else 3), y + (0 if petit == 1 else 16), petit, _silhouette(col, c == 3)))
        k += 1
    y = 8 + 4 * haut + 26
    x = 10
    for c, (col, lib) in enumerate(AGES):
        p.append('<circle cx="%d" cy="%d" r="10" fill="%s"/>' % (x + 10, y - 7, col) + _t(x + 28, y, str(n[c]), 25, TXT, True) + _t(x + 28 + 16 * len(str(n[c])) + 6, y, lib, 22, GRIS))
        x += 300
    return svg(1200, y + 14, ''.join(p), 'Sur 100 habitants : %s' % ', '.join('%d %s' % (q, l) for q, (_, l) in zip(n, AGES)))


def _pastille(x, y, plein, taille=11):
    if plein:
        return '<circle cx="%d" cy="%d" r="%d" fill="%s"/><path d="M%.1f %.1fl3.500 3.500 6-7" fill="none" stroke="#fff" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"/>' % (x, y, taille, BLEU, x - 4.5, y + .5)
    return '<circle cx="%d" cy="%d" r="%d" fill="#fff" stroke="%s" stroke-width="2"/>' % (x, y, taille - 1, '#A9B2C1')


OFFRE = {
    'services': ['A128', 'D506', 'D508', 'A122', 'A206', 'A207', 'A208', 'A126'], 'enfance': ['D502', 'D509', 'D504', 'D503', 'D505', 'D115'],
    'age': ['D401', 'D402', 'D403'], 'handicap': ['D603', 'D604', 'D605', 'D606', 'D602', 'D601'],
    'sante': ['D265', 'D281', 'D279', 'D277', 'D307', 'D113'], 'insertion': ['A122', 'D703', 'D710']}
OFFRE_NOMS = {'D401': 'Hébergement pour personnes âgées', 'D402': 'Soins à domicile pour personnes âgées', 'D403': 'Aide à domicile pour personnes âgées',
              'D603': 'Hébergement et accueil d’adultes', 'D604': 'Services d’aide pour adultes', 'D605': 'Travail protégé (ESAT)', 'D606': 'Soins à domicile pour adultes',
              'D601': 'Hébergement d’enfants', 'D602': 'Services à domicile pour enfants', 'A122': 'France Travail', 'D703': 'Hébergement et réinsertion', 'D710': 'Autre hébergement social',
              'D502': 'Crèche ou halte-garderie', 'D505': 'Accueil de loisirs', 'D115': 'Protection maternelle et infantile', 'A126': 'Point d’accès au droit'}


def _tableau_svg(titre, entetes, lignes, source, largeur, cols):
    """Petit tableau dessiné : [(libellé, [cellule svg(x, y)…])]."""
    p = [_t(0, 18, titre, 15, TXT, True)]
    for (x, anc), l, coul in zip(cols, entetes, (BLEU, GRIS)):
        p.append(_t(x, 42, l, 12.5, coul, True, anc))
    y = 50
    lib_l = min(x for x, _ in cols) - 44
    for lib, cells in lignes:
        ls = couper(lib, 14, lib_l, False, 2)
        h = 15 + 17 * len(ls)
        p.append('<path d="M0 %dh%d" stroke="%s" stroke-width="1"/>' % (y, largeur, LIGNE))
        for k, l in enumerate(ls):
            p.append(_t(0, y + 21 + 17 * k, l, 14, TXT))
        for c in cells:
            p.append(c(y + h / 2))
        y += h
    for k, l in enumerate(couper(source, 11, largeur, False, 2)):
        p.append(_t(0, y + 15 + 13 * k, l, 11, GRIS))
        fin = y + 15 + 13 * k
    return svg(largeur, int(fin + 6), ''.join(p), titre)


def panneau_offre(d, theme, largeur=370):
    """Ce qui existe sur place et dans l'intercommunalité : présent (coché) ou absent (cercle vide)."""
    eq = d.get('equipements') or {}
    codes = [c for c in OFFRE.get(theme, []) if c in eq]
    if not codes:
        return None
    c1, c2 = largeur - 108, largeur - 34

    def cell(x, n, fort):
        return lambda y: _pastille(int(x - 12), int(y), n > 0, 9) + _t(x + 4, y + 5, F.nombre(n), 14, BLEU if n and fort else TXT if n else GRIS, bool(n) and fort)
    lignes = []
    for c in codes:
        x = eq[c]['valeurs']
        lignes.append((OFFRE_NOMS.get(c, eq[c]['libelle']), [cell(c1, x.get('COM') or 0, True)] + ([cell(c2, x['EPCI'], False)] if x.get('EPCI') is not None else [])))
    return _tableau_svg('Ce qui existe près de chez vous', ['Commune', 'Interco.'], lignes, 'Source : Insee, base permanente des équipements %s.' % (d['millesimes'].get('bpe') or ''), largeur, [(c1, 'middle'), (c2, 'middle')])


def panneau_sante(d, largeur=370):
    """Professions de santé : combien exercent sur place, et classement ARS."""
    z = (d.get('zonage_sante') or {}).get('professions') or []
    pc = d.get('professionnels_commune')
    if not z:
        return panneau_offre(d, 'sante', largeur)
    cle = {'zmed': 'mg', 'zide': 'inf', 'zmk': 'kine', 'zsf': 'sf', 'zdent': 'dent', 'zortho': 'ortho'}
    lignes = []
    for q in z:
        n = pc.get(cle.get(q['champ']), 0) if pc is not None else None
        lib = q['libelle'].split(' (')[0].replace('zone ', '')
        pen = q['penurie_max']
        court = {'zmk': 'Kinésithérapeutes', 'zdent': 'Dentistes', 'zmed': 'Généralistes'}.get(q['champ'], q['profession'])
        lignes.append((court, [
            lambda y, n=n: _t(172, y + 5, 'n.d.' if n is None else F.nombre(n), 15, BLEU if n else GRIS, bool(n), 'middle'),
            lambda y, lib=lib, pen=pen: _t(212, y + 5, '▲ Manque le plus fort' if pen else '● ' + lib[0].upper() + lib[1:], 13, '#7A1F5C' if pen else GRIS, pen)]))
    s = _tableau_svg('Qui soigne sur place ?', ['Sur place', 'Classement de l’ARS'], lignes,
                     'ARS : Agence régionale de santé. Sources : Annuaire Santé (décembre 2026), zonages (%s).' % (d['zonage_sante'].get('date_maj') or ''), largeur, [(172, 'middle'), (212, 'start')])
    return s


def indicateurs_graphe(d, theme):
    return [i for i in C.cles(d, theme, 6) if i['type'] != 'nombre' and i['id'] not in ('pop', 'allocataires')][:3]


def visuel_theme(d, theme, largeur=370):
    """Le graphique le plus parlant du thème."""
    if theme == 'sante':
        return panneau_sante(d, largeur)
    if theme in ('services', 'handicap'):
        s = panneau_offre(d, theme, largeur)
        if s:
            return s
    inds = indicateurs_graphe(d, theme)
    if inds:
        return comparateur(d, inds, largeur)
    return panneau_offre(d, theme, largeur)


# ---------------------------------------------------------------- frises
def frise(etapes, largeur=860):
    """[(repère, titre, détail)] : étapes d'une séance ou d'un calendrier."""
    n = len(etapes)
    pas = largeur / n
    p = ['<path d="M%.1f 30H%.1f" stroke="%s" stroke-width="4"/>' % (pas / 2, largeur - pas / 2, TURQ)]
    bas = 0
    for k, (rep, titre, det) in enumerate(etapes):
        x = pas * (k + .5)
        p.append('<circle cx="%.1f" cy="30" r="24" fill="#fff" stroke="%s" stroke-width="4"/>' % (x, BLEU) + _t(x, 37, str(k + 1), 20, BLEU, True, 'middle'))
        y = 82
        p.append(_t(x, y, rep, 17, '#' + ACCENT_FONCE, True, 'middle'))
        for l in couper(titre, 18, pas - 22, True, 3):
            y += 23
            p.append(_t(x, y, l, 18, TXT, True, 'middle'))
        for l in couper(det, 15, pas - 26, False, 5):
            y += 20
            p.append(_t(x, y, l, 15, GRIS, False, 'middle'))
        bas = max(bas, y)
    return svg(largeur, int(bas + 14), ''.join(p), 'Étapes : ' + ', '.join(t for _, t, _ in etapes))


def icone_png(nom, taille=192):
    return png(icone_svg(nom, 192), taille)
