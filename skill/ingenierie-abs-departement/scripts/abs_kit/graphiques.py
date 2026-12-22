"""Graphiques des livrables : petits multiples « commune / intercommunalité / département / France ».

Une ligne par indicateur, chacune avec sa propre échelle (les unités diffèrent), une barre
par territoire, la valeur écrite au bout de la barre. Palette catégorielle validée
(contrôle daltonisme), la commune toujours dans la première couleur.
"""
import html

from . import format as F

COULEURS = {'COM': '#257de0', 'EPCI': '#f47230', 'DEP': '#00b894', 'FR': '#f2a600'}
TEXTE, TEXTE2, GRILLE = '#1f1f29', '#5f6273', '#e3e6ee'


def noms_niveaux(d):
    t = d['territoires']
    n = {'COM': t['COM']['nom'], 'DEP': t['DEP']['nom'] or 'Département', 'FR': 'France'}
    if t.get('EPCI'):
        n['EPCI'] = 'Intercommunalité'
    return n


def indicateurs_graphe(d, theme, maxi=6):
    inds = [i for i in d['indicateurs'] if i['theme'] == theme and i['valeurs'].get('COM') is not None
            and i['type'] != 'nombre' and sum(v is not None for v in i['valeurs'].values()) >= 2]
    inds.sort(key=lambda i: (i['classe'] not in ('fort', 'modere'), -(abs(i['ecart_dep'] or 0))))
    return inds[:maxi]


def png_theme(d, theme, chemin, largeur_cm=16.5, maxi=4):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    inds = indicateurs_graphe(d, theme, maxi)
    if not inds:
        return None
    noms = noms_niveaux(d)
    niv = [n for n in ('COM', 'EPCI', 'DEP', 'FR') if n in noms]
    h_ligne = 0.2 * len(niv) + 0.5
    fig, axes = plt.subplots(len(inds), 1, figsize=(largeur_cm / 2.54, h_ligne * len(inds) + 0.5), squeeze=False)
    plt.rcParams['font.family'] = 'DejaVu Sans'
    for ax, ind in zip(axes[:, 0], inds):
        vals = [ind['valeurs'].get(n) for n in niv]
        vmax = max([abs(v) for v in vals if v is not None] + [1e-9])
        for k, (n, v) in enumerate(zip(niv, vals)):
            y = len(niv) - 1 - k
            if v is None:
                ax.text(0, y, '  n.d.', va='center', fontsize=7, color=TEXTE2)
                continue
            ax.barh(y, v, height=0.62, color=COULEURS[n], edgecolor='white', linewidth=1)
            ax.text(v + vmax * 0.015 if v >= 0 else v - vmax * 0.015, y, F.valeur(ind, v, court=True), va='center',
                    ha='left' if v >= 0 else 'right', fontsize=7.5, color=TEXTE, fontweight='bold' if n == 'COM' else 'normal')
        ax.set_yticks(range(len(niv)))
        ax.set_yticklabels([noms[n] for n in reversed(niv)], fontsize=7.5, color=TEXTE2)
        ax.set_title(ind['libelle'] + ('  (' + ind['unite'] + ')' if ind['unite'] not in ('%',) and ind['type'] != 'indice' else ''),
                     fontsize=8.5, loc='left', color=TEXTE, fontweight='bold', pad=4)
        lo = min([v for v in vals if v is not None] + [0])
        ax.set_xlim(lo * 1.25 if lo < 0 else 0, vmax * 1.28)
        ax.axvline(0, color=TEXTE2, linewidth=0.6)
        for s in ('top', 'right', 'bottom'):
            ax.spines[s].set_visible(False)
        ax.spines['left'].set_color(GRILLE)
        ax.tick_params(axis='x', bottom=False, labelbottom=False)
        ax.tick_params(axis='y', length=0)
    fig.tight_layout(h_pad=0.8)
    fig.savefig(chemin, dpi=150, facecolor='white')
    plt.close(fig)
    return chemin


def png_ages(d, chemin, largeur_cm=16.5):
    """Structure par âge : commune et département (parts de la population)."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ages = d.get('ages')
    if not ages:
        return None
    noms = noms_niveaux(d)
    cl = [a[1] for a in ages['classes']]
    fig, ax = plt.subplots(figsize=(largeur_cm / 2.54, 2.6))
    w = 0.38
    for k, n in enumerate(('COM', 'DEP')):
        vals = ages['parts'].get(n) or []
        if not vals:
            continue
        xs = [i + (k - 0.5) * w for i in range(len(cl))]
        ax.bar(xs, vals, width=w, color=COULEURS[n], edgecolor='white', linewidth=1, label=noms[n])
        for x, v in zip(xs, vals):
            if v is not None:
                ax.text(x, v + 0.4, F.nombre(v, 1), ha='center', fontsize=7, color=TEXTE)
    ax.set_xticks(range(len(cl)))
    ax.set_xticklabels(cl, fontsize=8, color=TEXTE2)
    ax.set_ylabel('% de la population', fontsize=8, color=TEXTE2)
    ax.legend(frameon=False, fontsize=8, loc='upper right')
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis='y', labelsize=7, colors=TEXTE2)
    ax.grid(axis='y', color=GRILLE, linewidth=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(chemin, dpi=150, facecolor='white')
    plt.close(fig)
    return chemin


def svg_theme(d, theme):
    """Même graphique en SVG pour la page web, avec info-bulle native sur chaque barre."""
    inds = indicateurs_graphe(d, theme)
    if not inds:
        return ''
    noms = noms_niveaux(d)
    niv = [n for n in ('COM', 'EPCI', 'DEP', 'FR') if n in noms]
    W, gauche, droite = 640, 150, 70
    bar_h, gap = 16, 4
    bloc = 26 + len(niv) * (bar_h + gap) + 12
    H = bloc * len(inds)
    out = ['<svg viewBox="0 0 %d %d" width="100%%" role="img" aria-label="%s" xmlns="http://www.w3.org/2000/svg" style="font-family:inherit">'
           % (W, H, html.escape('Comparaison des indicateurs du thème'))]
    for b, ind in enumerate(inds):
        y0 = b * bloc
        vals = [ind['valeurs'].get(n) for n in niv]
        vmax = max([abs(v) for v in vals if v is not None] + [1e-9])
        lo = min([v for v in vals if v is not None] + [0])
        span = vmax - (lo if lo < 0 else 0)
        x0 = gauche + (-lo / span * (W - gauche - droite) if lo < 0 else 0)
        echelle = (W - gauche - droite) / span
        titre = ind['libelle'] + (' (' + ind['unite'] + ')' if ind['unite'] not in ('%',) and ind['type'] != 'indice' else '')
        out.append('<text x="0" y="%d" font-size="13" font-weight="600" fill="currentColor">%s</text>' % (y0 + 16, html.escape(titre)))
        for k, (n, v) in enumerate(zip(niv, vals)):
            y = y0 + 26 + k * (bar_h + gap)
            out.append('<text x="%d" y="%d" font-size="11" text-anchor="end" fill="#6b6b78">%s</text>' % (gauche - 8, y + 12, html.escape(noms[n])))
            if v is None:
                out.append('<text x="%d" y="%d" font-size="11" fill="#6b6b78">n.d.</text>' % (x0 + 4, y + 12))
                continue
            w = abs(v) * echelle
            x = x0 if v >= 0 else x0 - w
            lab = F.valeur(ind, v, court=True)
            out.append('<g><title>%s · %s : %s</title><rect x="%.1f" y="%d" width="%.1f" height="%d" rx="3" fill="%s"/>'
                       '<text x="%.1f" y="%d" font-size="11" %s fill="currentColor"%s>%s</text></g>'
                       % (html.escape(ind['libelle']), html.escape(noms[n]), html.escape(lab), x, y, max(w, 1), bar_h, COULEURS[n],
                          (x0 + w + 5) if v >= 0 else (x - 5), y + 12, '' if v >= 0 else 'text-anchor="end"',
                          ' font-weight="700"' if n == 'COM' else '', html.escape(lab)))
        out.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="#9a9aa6" stroke-width="1"/>' % (x0, x0, y0 + 24, y0 + 26 + len(niv) * (bar_h + gap)))
    out.append('</svg>')
    return ''.join(out)
