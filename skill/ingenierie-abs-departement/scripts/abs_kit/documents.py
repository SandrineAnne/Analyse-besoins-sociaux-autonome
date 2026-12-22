"""Livrables Word de l'ABS : rapport illustré, synthèse, cahier de concertation, fiche à compléter.

Principe : une page par idée. Les pages de lecture parlent à tous (chiffre, carte, question) ;
les tableaux complets, les définitions et les sources sont en annexe.
"""
import datetime
import os

from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as VA
from docx.shared import Cm, Pt

from . import cartes as K
from . import clair as C
from . import docx_outils as W
from . import format as F
from . import maquette as M
from . import nd as ND
from . import visuels as V
from .analyse import LIBELLE_CLASSE
from .ccas import LIGNES

ETAT = {'fort': ('▲', '7A1F5C'), 'modere': ('◆', '8A5A00'), 'favorable': ('✓', '1F6F5C'), 'tres_favorable': ('✓', '1F6F5C')}


def logo(r):
    p = (r.get('_appui') or {}).get('logo')
    return p if p and os.path.exists(p) else None


def auteur_carte(r):
    a = r.get('_appui') or {}
    return 'Auteur : %s.' % ', '.join(x for x in (a.get('organisme'), a.get('offre')) if x) if a.get('organisme') else ''


def carte(d, r, theme, largeur=1100, hauteur=500):
    s = K.carte_theme(d, theme, hauteur=hauteur, logo=logo(r), auteur=auteur_carte(r))
    return V.png(s, largeur) if s else None


def tuile(d, x):
    v = x['valeurs']
    i = x['id']
    dep = d['territoires']['DEP']['nom']
    val = C.valeur(x, v['COM'])
    comp = '%s : %s' % (dep, C.valeur(x, v['DEP'])) if v.get('DEP') is not None and x['type'] != 'nombre' else ''
    lib = C.COURT.get(i, x['libelle'])
    if i == 'pop':
        comp = 'recensement %s' % x['millesime']
    et = ETAT.get(x.get('classe'), ('', '')) if x.get('sens') else ('', '')
    return (val, lib, comp) + et


def tuiles_theme(d, theme):
    if theme == 'sante':
        return _tuiles_sante(d)
    if theme == 'services':
        return _tuiles_services(d)
    if theme == 'handicap':
        ici = len([x for x in d.get('finess_commune') or [] if x['theme'] == 'handicap'])
        ail = (d.get('finess_epci') or {}).get('handicap') or 0
        return [tuile(d, x) for x in C.cles(d, theme, 2)] + [(F.nombre(ici), 'établissement%s ou service%s spécialisé%s sur place' % (('s',) * 3 if ici > 1 else ('',) * 3), 'ailleurs dans l’intercommunalité : %s' % F.nombre(ail))]
    return [tuile(d, x) for x in C.cles(d, theme)]


def _tuiles_sante(d):
    pc = d.get('professionnels_commune')
    out = []
    x = C.ind(d, 'apl_mg')
    if pc is not None:
        n = pc.get('mg', 0)
        out.append((F.nombre(n), 'médecin%s généraliste%s sur place' % (('s', 's') if n > 1 else ('', '')), 'Annuaire Santé, décembre 2026'))
    if x and x['valeurs'].get('COM') is not None:
        out.append((F.nombre(x['valeurs']['COM'], 1), 'consultations de généraliste accessibles par an et par habitant', '%s : %s' % (d['territoires']['DEP']['nom'], F.nombre(x['valeurs']['DEP'], 1))))
    z = (d.get('zonage_sante') or {}).get('professions') or []
    z = [p for p in z if p.get('niveau') != 'NC']
    if z:
        n = sum(1 for p in z if p['penurie_max'])
        out.append(('%d sur %d' % (n, len(z)), 'professions classées « manque le plus fort » par l’ARS', 'dont %d dans tout le département' % sum(1 for p in z if p['penurie_max'] and p['generale_dep']) if n else '',
                    '▲' if n >= 3 else '', '7A1F5C'))
    return out[:3]


def _tuiles_services(d):
    eq = d.get('equipements') or {}
    val = lambda k, n: (eq.get(k) or {'valeurs': {}})['valeurs'].get(n) or 0
    n = len(d.get('inclusion_commune') or [])
    cs, csi = val('D506', 'COM') + val('D508', 'COM'), val('D506', 'EPCI') + val('D508', 'EPCI')
    return [(F.nombre(val('A128', 'COM')), 'France services sur place', 'intercommunalité : %s' % F.nombre(val('A128', 'EPCI'))),
            (F.nombre(cs), 'centres sociaux ou espaces de vie sociale' if cs > 1 else 'centre social ou espace de vie sociale', 'intercommunalité : %s' % F.nombre(csi)),
            (F.nombre(n), 'service%s d’insertion ou d’accès aux droits recensé%s' % (('s', 's') if n > 1 else ('', '')), 'data·inclusion, décembre 2026')]


def themes(d):
    return [c for c, _ in d['themes'] if c in C.NOMS]


def couverture(doc, d, r, surtitre, titre, lignes, statut=True):
    com = d['territoires']['COM']['nom']
    L = logo(r)
    t = M.grille(doc, [11, 6])
    a, b = t.rows[0].cells
    M.para(a, surtitre, 12, True, M.TURQ_F, premier=True, apres=0)
    if L:
        p = M.para(b, premier=True, align='droite', apres=0)
        M.image(p, L, 3.6, 'Logo %s' % ((r.get('_appui') or {}).get('organisme') or ''))
    M.espace(doc, 70)
    M.para(doc, com, 40 if len(com) < 18 else 32, True, M.BLEU, apres=0)
    M.para(doc, titre, 20, False, M.TXT, apres=10)
    M.image(M.para(doc, apres=14), V.png(V.illustration(), 1700), 17, 'Dessin : un village au bord de l’eau et ses habitants')
    M.filet(doc, taille=18, apres=10)
    for k, l in enumerate([x for x in lignes if x]):
        M.para(doc, l, 11.5 if k == 0 else 10.5, k == 0, M.TXT if k == 0 else M.GRIS, apres=3)
    M.espace(doc, 26)
    rang_themes(doc, d)
    if statut and str(r.get('statut', '')).startswith('premier jet'):
        M.espace(doc, 22)
        M.encadre(doc, 'Document de travail', ['Premier jet préparé à partir des données publiques, à relire et à compléter avec les partenaires.'], 'crayon', M.ROSE)


# ---------------------------------------------------------------- pages communes
def page_coup_oeil(doc, d, r, cles, retenir=True):
    com = d['territoires']['COM']['nom']
    M.titre_page(doc, 'loupe', 'L’essentiel', '%s d’un coup d’œil' % com, cible='essentiel')
    M.tuiles(doc, cles, 4, taille=19)
    M.para(doc, 'Si %s comptait 100 habitants' % com, 13, True, M.BLEU, apres=8, avant=8)
    s = V.cent_habitants(d)
    if s:
        M.image(M.para(doc, apres=4), V.png(s, 1700), 17, 'Répartition par âge de 100 habitants')
    l = [p for p in (C.phrase(d, x) for x in [C.ind(d, i) for i in ('menages_seuls', 'familles_mono', 'sans_voiture', 'taux_pauvrete', 'trajet_voiture', 'proprietaires')] if C.solide(x)) if p][:4]
    M.espace(doc, 6)
    M.puces(doc, l)


def page_themes(doc, d, r, liens=True):
    com = d['territoires']['COM']['nom']
    M.titre_page(doc, 'carte', 'L’essentiel', 'Dix thèmes, une lecture rapide', cible='themes')
    M.para(doc, 'Chaque thème compare %s à son département. Un repère signale un sujet à examiner ensemble : ce n’est pas un jugement.' % com, apres=6)
    t = M.grille(doc, [1.2, 4.1, 7.2, 4.5], len(themes(d)), marge=(150 if len(r.get('enjeux', [])) > 2 else 80, 80))
    for k, c in enumerate(themes(d)):
        row = t.rows[k].cells
        for x in row:
            x.vertical_alignment = VA.CENTER
            M.bord(x, bottom=(M.LIGNE, 4), **({'top': (M.LIGNE, 4)} if k == 0 else {}))
        M.image(row[0].paragraphs[0], V.icone_png(c), .8)
        p = row[1].paragraphs[0]
        if liens:
            M.lien(p, C.NOMS[c], 'theme_' + c, 11, True)
        else:
            M.ecrire(p, C.NOMS[c], 11, True, M.BLEU)
        M.ecrire(row[2].paragraphs[0], (r.get('themes') or {}).get(c, {}).get('message') or C.titre(d, c), 10)
        lib, coul, forme = C.STATUTS[C.statut(d, c)]
        p = row[3].paragraphs[0]
        M.ecrire(p, forme + ' ', 12, True, coul)
        M.ecrire(p, lib, 9.5, True, M.TXT)
    M.espace(doc, 6)


def page_enjeux(doc, d, r):
    en_ = r.get('enjeux', [])
    if len(r.get('enjeux', [])) > 2:
        M.nouvelle_page(doc)
        M.titre_page(doc, 'question', 'L’essentiel', 'Les sujets proposés au débat', cible='enjeux')
    else:
        M.para(doc, 'Les sujets proposés au débat', 14, True, M.BLEU, avant=8, apres=4)
    if not r.get('enjeux'):
        M.para(doc, r.get('sans_enjeu') or '')
    for k, en in enumerate(r.get('enjeux', []), 1):
        t = M.grille(doc, [1.7, 15.3], marge=(130, 90))
        a, b = t.rows[0].cells
        M.bord(a, bottom=(M.LIGNE, 4))
        M.bord(b, bottom=(M.LIGNE, 4))
        M.image(a.paragraphs[0], V.icone_png(en['theme']), 1.15)
        M.para(b, '%d. %s' % (k, en['titre']), 12.5, True, M.BLEU, premier=True, apres=5)
        for c in en.get('constats', [])[:2]:
            M.para(b, c, 10, apres=4)
        if en.get('questions'):
            p = M.para(b, apres=2)
            M.ecrire(p, 'Proposition à débattre : ', 10, True, M.TURQ_F)
            M.ecrire(p, en['questions'][0], 10, italique=True)
    if r.get('atouts'):
        M.espace(doc, 8)
        M.encadre(doc, 'Des points d’appui pour agir', r['atouts'], 'partenaires')


def visuels_theme(doc, d, r, theme, hauteur=500):
    """Graphique à gauche, carte à droite. 1 unité de dessin = 0,6 point : le texte reste lisible une fois imprimé."""
    g, c = V.visuel_theme(d, theme), carte(d, r, theme, hauteur=hauteur)
    if g and c:
        t = M.grille(doc, [7.75, 9.25], marge=(20, 30))
        haut = 0.0212 * (hauteur + 110)
        M.image_max(t.rows[0].cells[0].paragraphs[0], V.png(g, 950), 7.5, haut, 'Graphique : %s' % C.NOMS[theme])
        p = t.rows[0].cells[1].paragraphs[0]
        M.image_max(p, c, 8.75, haut + 1.5, 'Carte : %s' % K.CARTES[theme][1])
        p.alignment = 2
    elif g or c:
        M.image_max(M.para(doc, align='centre'), c or V.png(g, 950), 9.5, 11)
    ln = notes_graphe(d, theme)
    if ln:
        M.para(doc, 'n.d. = non disponible. ' + ' '.join(ln), 8.5, couleur=M.GRIS, avant=6, apres=0)


def notes_graphe(d, theme):
    """Raisons des « n.d. » visibles dans le graphique du thème."""
    if theme in ('services', 'handicap'):
        return []
    if theme == 'sante':
        return [] if d.get('professionnels_commune') is not None else ['Le nombre de professionnels n’a pas pu être lu dans l’Annuaire Santé.']
    return ND.notes(d, V.indicateurs_graphe(d, theme))


def rang_themes(doc, d):
    """Les dix pictogrammes et leur nom, en bas de couverture."""
    l = themes(d)
    t = M.grille(doc, [3.4] * 5, (len(l) + 4) // 5, marge=(70, 30))
    for k, c in enumerate(l):
        x = t.rows[k // 5].cells[k % 5]
        p = M.para(x, premier=True, align='centre', apres=2)
        M.image(p, V.icone_png(c), 1.0)
        M.para(x, C.NOMS[c], 9, True, M.BLEU, align='centre', apres=0)


def page_theme(doc, d, r, theme):
    txt = (r.get('themes') or {}).get(theme) or {}
    M.titre_page(doc, theme, C.NOMS[theme], txt.get('message') or C.titre(d, theme), C.STATUTS[C.statut(d, theme)], 2, 'theme_' + theme)
    it = tuiles_theme(d, theme)
    if it:
        M.tuiles(doc, it, max(2, len(it)))
    q = (r.get('questions') or {}).get(theme) or []
    txts = txt.get('commentaire') or C.phrases(d, theme)
    haut = 420 - 40 * bool(notes_graphe(d, theme)) - 55 * (len(q) > 2) - 45 * (len(q) > 2 and bool(notes_graphe(d, theme))) - 28 * max(0, len(txts) - 3) - 22 * any(len(x[1]) > 42 for x in it) - 16 * sum(len(x) > 92 for x in txts) - 20 * (len(txt.get('message') or C.titre(d, theme)) > 58)
    visuels_theme(doc, d, r, theme, haut)
    M.para(doc, 'En clair', 13, True, M.BLEU, apres=6, avant=14)
    M.puces(doc, txts)
    M.espace(doc, 6)
    if q:
        M.encadre(doc, 'Propositions à débattre avec les habitants et les partenaires', q)
    p = M.para(doc, apres=0)
    M.ecrire(p, 'Pour aller plus loin : ', 9, True, M.GRIS)
    M.lien(p, 'tous les chiffres du thème, en annexe A', 'annexe_' + theme, 9)


# ---------------------------------------------------------------- rapport
def rapport(d, r, chemin, outils):
    """`outils` : fonctions des tableaux complets (livrables.py)."""
    t = d['territoires']
    com = t['COM']['nom']
    epci = bool(t.get('EPCI'))
    doc = M.document()
    couverture(doc, d, r, 'ANALYSE DES BESOINS SOCIAUX', 'Comprendre les besoins, en parler, choisir ensemble', [
        r.get('auteur') or '', 'Rapport pour le conseil d’administration · %s' % (r.get('sous_titre') or ''),
        'Données publiques vérifiées le %s' % datetime.date.today().strftime('%d/%m/%Y'), r.get('mention') or ''])
    M.nouvelle_page(doc)

    M.titre_page(doc, 'services', 'Mode d’emploi', 'Lire ce rapport en trois minutes')
    M.para(doc, 'Ce rapport décrit la population %s et ses besoins, à partir des données publiques. Il sert de point de départ : les habitants, les élus et les partenaires disent ensuite ce que les chiffres ne montrent pas.' % F.de_(com), apres=8)
    g = M.grille(doc, [1.4, 7.1, 1.4, 7.1], 3, marge=(90, 80))
    blocs = [('loupe', 'L’essentiel', 'Quatre pages : les chiffres clés, les dix thèmes et les sujets à débattre.', 'essentiel'),
             ('demo', 'Une page par thème', 'Trois chiffres, une carte, des phrases simples et des propositions à débattre.', 'theme_demo'),
             ('piste', 'Des pistes', 'Des idées à discuter, jamais des conclusions.', 'pistes'),
             ('partenaires', 'Les partenaires', 'Qui associer, et l’appui disponible.', 'partenaires'),
             ('carte', 'Les annexes', 'Tous les tableaux, les définitions, les sources et le projet de délibération.', 'annexes'),
             ('crayon', 'Ce qu’il reste à compléter', 'La liste de ce que seuls le CCAS et ses partenaires savent.', 'completer')]
    for k, (ic, ti, tx, ci) in enumerate(blocs):
        a, b = g.rows[k // 2].cells[(k % 2) * 2], g.rows[k // 2].cells[(k % 2) * 2 + 1]
        M.image(a.paragraphs[0], V.icone_png(ic), .95)
        M.lien(b.paragraphs[0], ti, ci, 11.5, True)
        M.para(b, tx, 10, apres=0)
    M.para(doc, 'Les repères utilisés', 13, True, M.BLEU, avant=14, apres=4)
    g = M.grille(doc, [1.0, 5.2, 10.8], len(C.STATUTS), marge=(50, 60))
    expl = {'fort': 'Au moins un chiffre s’écarte nettement du département, dans le sens du besoin.', 'surveiller': 'Un seul chiffre s’écarte un peu.',
            'peu': 'La commune compte trop peu de personnes concernées : la connaissance du terrain prime.', 'proche': 'Pas d’écart notable.',
            'favorable': 'Plusieurs chiffres sont meilleurs que dans le département.'}
    for k, (c, (lib, coul, forme)) in enumerate(C.STATUTS.items()):
        row = g.rows[k].cells
        M.ecrire(row[0].paragraphs[0], forme, 14, True, coul)
        M.ecrire(row[1].paragraphs[0], lib, 10.5, True)
        M.ecrire(row[2].paragraphs[0], expl[c], 10)
    M.espace(doc, 6)
    M.encadre(doc, 'Trois précautions de lecture', [
        'Un écart est un signal à examiner avec les partenaires, pas une conclusion.',
        '« n.d. » veut dire « non disponible ». Ce n’est ni un zéro ni un oubli : la raison est toujours donnée sous le tableau ou sous la carte.',
        'Aucune personne ne peut être reconnue : toutes les données sont publiques et regroupées.'], 'loupe')
    M.nouvelle_page(doc)

    page_coup_oeil(doc, d, r, outils['cles'](d))
    M.nouvelle_page(doc)
    page_themes(doc, d, r)
    page_enjeux(doc, d, r)
    apres_carte = False
    for c in themes(d):
        if not apres_carte:
            M.nouvelle_page(doc)
        apres_carte = False
        page_theme(doc, d, r, c)
        if c == 'demo':
            crt = outils['carte_generale'](chemin)
            if crt:
                M.paysage(doc)
                M.image(M.para(doc, align='centre', apres=0), crt, 24.6, 'Carte des établissements et services autour de %s' % com)
                M.portrait(doc)
                apres_carte = True

    # pistes
    M.nouvelle_page(doc)
    M.titre_page(doc, 'piste', 'Et maintenant ?', 'Des pistes à discuter', cible='pistes')
    if r.get('enjeux'):
        for e in r['enjeux']:
            if e.get('piste'):
                g = M.grille(doc, [1.5, 11.0, 4.5], marge=(80, 90))
                a, b, c = g.rows[0].cells
                for x in (a, b, c):
                    M.bord(x, bottom=(M.LIGNE, 4))
                M.image(a.paragraphs[0], V.icone_png(e['theme']), 1.0)
                M.para(b, C.NOMS.get(e['theme'], ''), 11, True, M.BLEU, premier=True, apres=1)
                M.para(b, e['piste'], 10, apres=0)
                M.para(c, 'Priorité pour le CCAS', 9, True, M.GRIS, premier=True, apres=2)
                M.para(c, '☐ forte   ☐ moyenne   ☐ faible', 9, apres=0)
    else:
        M.para(doc, r.get('sans_enjeu') or '')
    if r.get('qualitatif'):
        M.para(doc, 'Ce que disent les acteurs du territoire', 13, True, M.BLEU, avant=12)
        M.puces(doc, r['qualitatif'])
    M.para(doc, 'Les prochaines étapes', 13, True, M.BLEU, avant=16, apres=6)
    M.image(M.para(doc), V.png(V.frise(ETAPES_ABS), 1700), 17, 'Calendrier de l’analyse des besoins sociaux')

    # partenaires et appui
    M.nouvelle_page(doc)
    M.titre_page(doc, 'partenaires', 'Construire ensemble', 'Les partenaires à associer', cible='partenaires')
    M.para(doc, 'Le diagnostic se construit avec les acteurs de la prévention et du développement social (code de l’action sociale et des familles, article R. 123-1). Le cahier de concertation fournit tout pour animer la rencontre.', apres=6)
    ps = r.get('partenaires', [])
    g = M.grille(doc, [8.5, 8.5], marge=(20, 60))
    m = (len(ps) + 1) // 2
    M.puces(g.rows[0].cells[0], ps[:m], 10, premier=True)
    M.puces(g.rows[0].cells[1], ps[m:], 10, premier=True)
    ap = r.get('_appui')
    if ap:
        org = ap.get('organisme', '')
        M.para(doc, 'L’appui %s%s%s' % ('du ' if org.startswith('Département') else 'de ', org, (' · ' + ap['offre']) if ap.get('offre') else ''), 13, True, M.BLEU, avant=14)
        outils['appui'](doc, d, ap)

    # annexes
    M.nouvelle_page(doc)
    M.titre_page(doc, 'loupe', 'Annexes', 'Annexe A. Tous les chiffres, thème par thème', cible='annexes')
    M.para(doc, 'La colonne « Lecture » compare la commune au département, dans le sens du besoin : « écart marqué » au-delà de 25 % d’écart, « écart modéré » entre 10 et 25 % (en points pour les évolutions). Les effectifs inférieurs à 20 ne sont pas comparés. « Contexte » : chiffre descriptif, sans jugement.', 9.5, couleur=M.GRIS)
    for code, nom in d['themes']:
        lig = outils['lignes'](d, code, epci)
        if not lig:
            continue
        h = doc.add_heading(nom, 2)
        M.signet(h, 'annexe_' + code)
        W.tableau(doc, outils['entetes'](d, epci), lig, largeurs=[6.4, 2.1, 1.9, 2.1, 2.1, 2.4] if epci else [7.6, 2.3, 2.3, 2.3, 2.5], accent=M.BLEU,
                  aligns=[None, 'droite'] + (['droite'] if epci else []) + ['droite', 'droite', None], taille=9)
        outils['notes_nd'](doc, d, code)
        for titre, lst in outils['complements'](d, code):
            M.para(doc, titre, 10, True, M.BLEU, avant=9, apres=4)
            M.puces(doc, lst, 9.5, 3)
        M.espace(doc, 14)
    outils['annexes'](doc, d, r)
    M.pied(doc, 'Analyse des besoins sociaux · %s · données publiques' % com)
    doc.save(chemin)
    return chemin


ETAPES_ABS = [('Maintenant', 'Relire et compléter', 'Le CCAS ajoute ses chiffres d’activité et ses observations.'),
              ('2 à 3 mois', 'Concerter', 'Réunion ou entretiens avec les partenaires et des habitants.'),
              ('Ensuite', 'Choisir', 'Les élus retiennent deux ou trois priorités.'),
              ('Avant le 31/12/2027', 'Présenter', 'Rapport présenté au conseil d’administration, qui délibère.'),
              ('Chaque année', 'Suivre', 'Un thème approfondi au moment du budget.')]


# ---------------------------------------------------------------- synthèse recto verso
def synthese(d, r, chemin, outils):
    com = d['territoires']['COM']['nom']
    doc = M.document()
    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Cm(1.2)
    t = M.grille(doc, [13, 4], marge=(10, 60))
    a, b = t.rows[0].cells
    M.para(a, 'ANALYSE DES BESOINS SOCIAUX · SYNTHÈSE POUR LES ÉLUS', 9.5, True, M.TURQ_F, premier=True, apres=0)
    M.para(a, com, 26, True, M.BLEU, apres=0)
    if logo(r):
        M.image(M.para(b, premier=True, align='droite', apres=0), logo(r), 3.0, 'Logo')
    M.image(M.para(doc, apres=2), V.png(V.illustration(), 1700), 12.5, 'Dessin : un village et ses habitants')
    doc.paragraphs[-1].alignment = 1
    M.filet(doc, apres=4)
    M.espace(doc, 6)
    M.tuiles(doc, outils['cles'](d), 4, taille=18)
    s = V.cent_habitants(d)
    if s:
        M.para(doc, 'Si %s comptait 100 habitants' % com, 13, True, M.BLEU, avant=4, apres=6)
        M.image(M.para(doc, apres=8), V.png(s, 1700), 16.5, 'Répartition par âge de 100 habitants')
    M.para(doc, 'Ce qu’il faut retenir', 13, True, M.BLEU, avant=4, apres=5)
    lis = [en['titre'] + '.' for en in r.get('enjeux', [])[:4]]
    M.puces(doc, (r.get('resume', [])[:1] + ['Sujets à examiner : ' + ' ; '.join(C.NOMS[en['theme']].lower() for en in r['enjeux'][:5]) + '.'] + [en['constats'][0] for en in r['enjeux'][:2] if en.get('constats')]) if lis else r.get('resume', [])[:4], 10, 4)
    M.nouvelle_page(doc)
    M.para(doc, 'Les sujets proposés au débat', 14, True, M.BLEU, apres=6)
    if r.get('enjeux'):
        for k, en in enumerate(r['enjeux'][:5], 1):
            g = M.grille(doc, [1.3, 15.7], marge=(80, 70))
            a, b = g.rows[0].cells
            M.bord(a, bottom=(M.LIGNE, 4))
            M.bord(b, bottom=(M.LIGNE, 4))
            M.image(a.paragraphs[0], V.icone_png(en['theme']), .85)
            M.para(b, '%d. %s' % (k, en['titre']), 11.5, True, M.BLEU, premier=True, apres=2)
            if en.get('questions'):
                M.para(b, en['questions'][0], 9.5, apres=0, italique=True)
    else:
        M.para(doc, r.get('sans_enjeu') or '', 10)
    th = r['enjeux'][0]['theme'] if r.get('enjeux') else 'demo'
    M.espace(doc, 16)
    g = M.grille(doc, [8.6, 8.4], marge=(20, 60))
    a, b = g.rows[0].cells
    if r.get('pistes'):
        M.para(a, 'Des pistes à discuter', 13, True, M.BLEU, premier=True, apres=6)
        M.puces(a, [p['texte'] for p in r['pistes'][:3]], 9.5, 6)
    else:
        M.para(a, 'Dix thèmes à parcourir ensemble', 13, True, M.BLEU, premier=True, apres=6)
        M.puces(a, ['%s : %s' % (C.NOMS[c], C.STATUTS[C.statut(d, c)][0].lower()) for c in themes(d)], 9.5, 4)
    if r.get('atouts'):
        p = M.para(a, apres=2, avant=4)
        M.ecrire(p, 'Point d’appui : ', 9.5, True, M.TURQ_F)
        M.ecrire(p, r['atouts'][0], 9.5)
    crt = carte(d, r, th, hauteur=330)
    if crt:
        M.image_max(M.para(b, premier=True, align='droite', apres=0), crt, 7.9, 8.6, 'Carte : %s' % K.CARTES[th][1])
    M.para(doc, 'Et maintenant ?', 13, True, M.BLEU, avant=12, apres=6)
    M.image(M.para(doc, apres=2), V.png(V.frise([(a, b, '') for a, b, _ in ETAPES_ABS]), 1700), 16, 'Étapes')
    M.para(doc, 'Sources : Insee, CNAF, DREES, ARS, France Travail-DARES, FINESS, Annuaire Santé, SSMSI, ADEME, LOVAC, DGFiP, data·inclusion, Éducation nationale. Données publiques regroupées ; aucune donnée personnelle.%s'
           % ((' ' + r['mention'] + '.') if r.get('mention') else ''), 7.5, couleur=M.GRIS, apres=0)
    doc.save(chemin)
    return chemin


# ---------------------------------------------------------------- cahier de concertation
SEANCE = [('10 min', 'Accueillir', 'Rappeler le but et les règles : on parle de situations, jamais de personnes.'),
          ('15 min', 'Découvrir', 'Lire ensemble la page « d’un coup d’œil ».'),
          ('40 min', 'Débattre', 'Un groupe par fiche thématique : 15 à 20 minutes chacune.'),
          ('15 min', 'Choisir', 'Chacun place trois gommettes sur ses priorités.'),
          ('10 min', 'Conclure', 'Relire les idées et dire ce qui va suivre.')]


def fiche_theme(doc, d, r, theme):
    txt = (r.get('themes') or {}).get(theme) or {}
    M.titre_page(doc, theme, 'Fiche à débattre · ' + C.NOMS[theme], txt.get('message') or C.titre(d, theme), C.STATUTS[C.statut(d, theme)], 2, 'fiche_' + theme)
    it = tuiles_theme(d, theme)
    if it:
        M.tuiles(doc, it, max(2, len(it)), taille=18)
    q = ((r.get('questions') or {}).get(theme) or [])[:2]
    visuels_theme(doc, d, r, theme, 300)
    M.espace(doc, 8)
    if q:
        M.encadre(doc, 'Propositions pour lancer l’échange', q, taille=10)
    g = M.grille(doc, [5.66] * 3, marge=(70, 100))
    for c, ti in zip(g.rows[0].cells, ('Ce que nous observons', 'Ce qui existe déjà', 'Ce que nous pourrions faire')):
        M.bord(c, top=(M.TURQ, 18), left=(M.LIGNE, 4), right=(M.LIGNE, 4), bottom=(M.LIGNE, 4))
        M.para(c, ti, 10.5, True, M.BLEU, premier=True, apres=0)
        M.lignes_a_ecrire(c, 7)
    M.espace(doc, 9)
    M.para(doc, 'Pour notre groupe, ce sujet est :   ☐ une priorité    ☐ important    ☐ à suivre        Gommettes : ______', 10, True, apres=0)


def concertation(d, r, chemin, outils):
    com = d['territoires']['COM']['nom']
    doc = M.document()
    doc.sections[0].top_margin = doc.sections[0].bottom_margin = Cm(1.4)
    couverture(doc, d, r, 'CAHIER DE CONCERTATION', 'Parlons ensemble des besoins de nos habitants', [
        'Pour animer une rencontre avec les habitants, les associations et les partenaires', 'Tout est prêt à imprimer : déroulé, fiches par thème, vote, entretiens et questionnaire.', r.get('mention') or ''], statut=False)
    M.nouvelle_page(doc)
    M.titre_page(doc, 'calendrier', 'Animer la rencontre', 'Une réunion d’une heure trente, clés en main')
    M.image(M.para(doc, apres=18), V.png(V.frise(SEANCE), 1700), 17, 'Déroulé de la séance en cinq temps')
    g = M.grille(doc, [8.5, 8.5], marge=(40, 80))
    a, b = g.rows[0].cells
    M.para(a, 'À préparer', 12, True, M.BLEU, premier=True)
    M.puces(a, ['Imprimer la page « d’un coup d’œil » en A3 et l’afficher.', 'Imprimer les fiches choisies : trois ou quatre suffisent.', 'Des feutres et trois gommettes par personne.',
                'Un animateur, et un rapporteur par table.', 'Inviter en priorité les partenaires listés page « Qui inviter ».'], 10)
    M.para(b, 'Les règles du jeu', 12, True, M.BLEU, premier=True)
    M.puces(b, ['On parle de situations, jamais d’une personne que l’on pourrait reconnaître.', 'Les chiffres ouvrent la discussion : ils peuvent être contredits par le terrain.',
                'Chacun s’exprime, les désaccords sont notés.', 'Les idées sont restituées aux participants.'], 10)
    M.espace(doc, 16)
    en = [e['theme'] for e in r.get('enjeux', [])]
    ordre = en + [c for c in themes(d) if c not in en]
    M.encadre(doc, 'Par quelles fiches commencer ?', (['%s : %s' % (C.NOMS[c], (r.get('themes') or {}).get(c, {}).get('message') or C.titre(d, c)) for c in en] if en else
              ['Aucun écart net ne ressort des données : choisissez avec les partenaires les thèmes qui les préoccupent.']), 'piste')
    M.nouvelle_page(doc)
    page_coup_oeil(doc, d, r, outils['cles'](d))
    M.nouvelle_page(doc)
    page_themes(doc, d, r, liens=False)
    for c in ordre:
        M.nouvelle_page(doc)
        fiche_theme(doc, d, r, c)
    # synthèse collective
    M.nouvelle_page(doc)
    M.titre_page(doc, 'piste', 'En fin de rencontre', 'Nos priorités')
    M.para(doc, 'Compter les gommettes, puis écrire avec les participants les trois priorités retenues.', apres=6)
    g = M.grille(doc, [1.2, 5.6, 5.6, 4.6], 4, marge=(80, 90))
    for c, l in zip(g.rows[0].cells, ('', 'La priorité', 'Une première action possible', 'Qui peut agir ?')):
        M.bord(c, bottom=(M.TURQ, 18))
        M.ecrire(c.paragraphs[0], l, 10.5, True, M.BLEU)
    for k in range(1, 4):
        for i, c in enumerate(g.rows[k].cells):
            M.bord(c, bottom=(M.LIGNE, 6), left=(M.LIGNE, 4), right=(M.LIGNE, 4))
            if i == 0:
                M.ecrire(c.paragraphs[0], str(k), 20, True, M.TURQ_F)
            else:
                M.lignes_a_ecrire(c, 5, 18)
    M.para(doc, 'Compter les gommettes', 12, True, M.BLEU, avant=14, apres=4)
    g = M.grille(doc, [1.1, 5.4, 2.0, 1.1, 5.4, 2.0], 5, marge=(60, 60))
    for k, c in enumerate(themes(d)):
        x = g.rows[k % 5].cells[(k // 5) * 3:(k // 5) * 3 + 3]
        M.image(x[0].paragraphs[0], V.icone_png(c), .65)
        M.ecrire(x[1].paragraphs[0], C.NOMS[c], 10.5)
        M.bord(x[2], top=(M.LIGNE, 6), left=(M.LIGNE, 6), right=(M.LIGNE, 6), bottom=(M.LIGNE, 6))
        for y in x:
            y.vertical_alignment = VA.CENTER
    # qui inviter
    M.nouvelle_page(doc)
    M.titre_page(doc, 'partenaires', 'Préparer', 'Qui inviter ?')
    ps = r.get('partenaires', [])
    g = M.grille(doc, [.8, 8.9, 3.4, 3.9], len(ps) + 1, marge=(55, 70))
    for c, l in zip(g.rows[0].cells, ('', 'Partenaire', 'Contact', 'Présence confirmée')):
        M.bord(c, bottom=(M.TURQ, 18))
        M.ecrire(c.paragraphs[0], l, 10, True, M.BLEU)
    for k, x in enumerate(ps, 1):
        for i, c in enumerate(g.rows[k].cells):
            M.bord(c, bottom=(M.LIGNE, 4))
        M.ecrire(g.rows[k].cells[0].paragraphs[0], '☐', 11)
        nom, _, det = x.partition(' : ')
        M.ecrire(g.rows[k].cells[1].paragraphs[0], nom, 10, True)
        if det:
            M.para(g.rows[k].cells[1], det, 9, couleur=M.GRIS, apres=0)
    # entretien
    M.nouvelle_page(doc)
    M.titre_page(doc, 'question', 'Écouter', 'Proposition de guide d’entretien avec un partenaire')
    M.para(doc, 'Structure : ______________________________        Date : ______________        Entretien mené par : ____________________', 10, apres=8)
    for q in ('Votre structure et son public dans la commune : combien de personnes, quelle évolution depuis trois ans ?', 'Quelles difficultés rencontrez-vous le plus souvent ?',
              'Quels besoins restent sans réponse aujourd’hui, et pourquoi ?', 'Qu’est-ce qui fonctionne bien et devrait être gardé ou étendu ?', 'Que pourrions-nous mieux faire ensemble ?'):
        g = M.grille(doc, [17], marge=(60, 100))
        c = g.rows[0].cells[0]
        M.bord(c, left=(M.TURQ, 24))
        M.para(c, q, 11, True, M.BLEU, premier=True, apres=0)
        M.lignes_a_ecrire(c, 4)
        M.espace(doc, 6)
    # questionnaire
    M.nouvelle_page(doc)
    M.titre_page(doc, 'crayon', 'Écouter', 'Votre avis compte : questionnaire pour les habitants')
    M.para(doc, 'Cinq questions, deux minutes. Ce questionnaire est anonyme : n’écrivez ni nom, ni adresse, ni information sur votre santé.', 10.5, True, M.TXT, apres=8)
    Q = [('Depuis un an, avez-vous renoncé à une démarche, à des soins ou à une aide ?', ['☐ non', '☐ oui, à une démarche', '☐ oui, à des soins', '☐ oui, à une aide'], 'Pourquoi ?'),
         ('En cas de difficulté, savez-vous à qui vous adresser ?', ['☐ oui', '☐ pas vraiment', '☐ non'], None),
         ('Quels services vous manquent près de chez vous ?', [], ''),
         ('Vous sentez-vous seul ou seule ?', ['☐ jamais', '☐ parfois', '☐ souvent'], None),
         ('Une idée pour mieux vivre %s ?' % F.a_(com), [], '')]
    for k, (q, cases, suite) in enumerate(Q, 1):
        g = M.grille(doc, [1.2, 15.8], marge=(70, 80))
        a, b = g.rows[0].cells
        M.ecrire(a.paragraphs[0], str(k), 18, True, M.TURQ_F)
        M.para(b, q, 11.5, True, M.BLEU, premier=True, apres=3)
        if cases:
            M.para(b, '      '.join(cases), 11, apres=2)
        if suite is not None:
            if suite:
                M.para(b, suite, 10, couleur=M.GRIS, apres=0)
            M.lignes_a_ecrire(b, 2 if suite else 3, 19)
    M.para(doc, 'Merci. À déposer à la mairie ou au CCAS.', 10.5, True, M.TURQ_F, avant=8)
    M.pied(doc, 'Cahier de concertation · %s' % com)
    doc.save(chemin)
    return chemin


# ---------------------------------------------------------------- fiche à compléter
def completer(d, r, chemin, outils):
    com = d['territoires']['COM']['nom']
    doc = M.document()
    doc.sections[0].top_margin = doc.sections[0].bottom_margin = Cm(1.5)
    items = r.get('_completer') or []
    n = len([i for i in d['indicateurs'] if i['valeurs'].get('COM') is not None])
    n1 = sum(1 for x in items if x['priorite'] == 1)
    M.titre_page(doc, 'crayon', 'À compléter · ' + com, 'Ce que seuls le CCAS et ses partenaires savent')
    M.tuiles(doc, [(str(n), 'chiffres publics déjà prêts', 'comparés au département et à la France'), (str(n1), 'points indispensables', 'à faire avant de présenter le rapport', '▲', '7A1F5C'),
                   ('31/12/2027', 'date limite', 'présentation au conseil d’administration')], 3)
    for prio, ti, ic in ((1, 'Indispensable', 'calendrier'), (2, 'Utile pour enrichir', 'loupe'), (3, 'Pour aller plus loin', 'piste')):
        l = [x for x in items if x['priorite'] == prio]
        if not l:
            continue
        g = M.grille(doc, [1.1, 15.9], marge=(100, 50))
        g.rows[0].cells[0].vertical_alignment = g.rows[0].cells[1].vertical_alignment = VA.CENTER
        M.image(g.rows[0].cells[0].paragraphs[0], V.icone_png(ic), .75)
        M.ecrire(g.rows[0].cells[1].paragraphs[0], ti, 13, True, M.BLEU)
        g = M.grille(doc, [.8, 8.2, 3.2, 4.8], len(l) + 1, marge=(90, 80))
        W.repeter_entete(g.rows[0])
        for c, h in zip(g.rows[0].cells, ('', 'À faire', 'Qui', 'Pourquoi')):
            M.bord(c, bottom=(M.TURQ, 14))
            M.ecrire(c.paragraphs[0], h, 9, True, M.GRIS)
        for k, x in enumerate(l, 1):
            row = g.rows[k].cells
            for c in row:
                M.bord(c, bottom=(M.LIGNE, 4))
            M.ecrire(row[0].paragraphs[0], '☐', 11, True, M.BLEU)
            M.ecrire(row[1].paragraphs[0], x['quoi'], 9, prio == 1)
            M.ecrire(row[2].paragraphs[0], x['qui'], 9)
            M.ecrire(row[3].paragraphs[0], x['pourquoi'], 9, couleur=M.GRIS)
        M.espace(doc, 14)
    M.nouvelle_page(doc)
    outils['activite'](doc, d)
    ap = r.get('_appui')
    if ap and (ap.get('accompagnement') or ap.get('contact')):
        M.espace(doc, 8)
        M.encadre(doc, ap.get('titre_accompagnement') or 'Votre accompagnement', ap.get('accompagnement', []), 'partenaires', taille=9.5)
        if ap.get('contact'):
            M.para(doc, ap['contact'], 9, couleur=M.GRIS, italique=True)
    M.pied(doc, 'À compléter · %s' % com)
    doc.save(chemin)
    return chemin
