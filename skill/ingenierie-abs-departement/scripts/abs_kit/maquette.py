"""Mise en page Word : grilles, bandeaux de thème, tuiles, encadrés, fiches. Fond blanc, filets fins, pictogrammes."""
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as VA, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, Emu

from . import docx_outils as W
from . import visuels as V

from .marque import PRINCIPALE, ACCENT, ACCENT_FONCE  # noqa: E402

BLEU, TURQ, TURQ_F, ROSE, TXT, GRIS, LIGNE = PRINCIPALE, ACCENT, ACCENT_FONCE, 'ED6E6C', '1D2430', '5B6470', 'D5DAE3'


def document():
    doc = W.document(BLEU)
    n = doc.styles['Normal']
    n.font.size = Pt(10.5)
    n.font.color.rgb = W.rgb(TXT)
    n.paragraph_format.space_after = Pt(7)
    n.paragraph_format.line_spacing = 1.25
    for k, t, av in ((1, 20, 0), (2, 15, 10), (3, 12, 8)):
        h = doc.styles['Heading %d' % k]
        h.font.size = Pt(t)
        f = h.element.rPr.rFonts
        for a in list(f.attrib):
            if 'Theme' in a:
                del f.attrib[a]
        for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
            f.set(qn('w:' + a), 'Arial')
        h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(av), Pt(5)
    for nom in ('List Bullet', 'List Number'):
        doc.styles[nom].font.size = Pt(10.5)
    # langue française pour le correcteur et les lecteurs d'écran
    rpr = doc.styles.element.find(qn('w:docDefaults')).find(qn('w:rPrDefault')).find(qn('w:rPr'))
    lang = rpr.find(qn('w:lang'))
    if lang is None:
        lang = OxmlElement('w:lang')
        rpr.append(lang)
    lang.set(qn('w:val'), 'fr-FR')
    return doc


def bord(cell, **cotes):
    """bord(c, top=('44BDD0', 18), left=None…) : épaisseur en huitièmes de point."""
    pr = cell._tc.get_or_add_tcPr()
    b = pr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders')
        pr.append(b)
    for cote in ('top', 'left', 'bottom', 'right'):
        if cote in cotes:
            x = OxmlElement('w:' + cote)
            v = cotes[cote]
            x.set(qn('w:val'), 'single' if v else 'nil')
            if v:
                x.set(qn('w:color'), v[0])
                x.set(qn('w:sz'), str(v[1]))
            b.append(x)


def _insecable(row):
    pr = row._tr.get_or_add_trPr()
    pr.append(OxmlElement('w:cantSplit'))


def grille(parent, largeurs, lignes=1, marge=(40, 90)):
    """Tableau de mise en page, sans bordure, largeurs fixes en cm."""
    t = parent.add_table(rows=lignes, cols=len(largeurs))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    lay = OxmlElement('w:tblLayout')
    lay.set(qn('w:type'), 'fixed')
    t._tbl.tblPr.append(lay)
    W.marges_cellule(t, *marge)
    for i, w in enumerate(largeurs):
        t.columns[i].width = Cm(w)
    for r in t.rows:
        _insecable(r)
        for i, w in enumerate(largeurs):
            r.cells[i].width = Cm(w)
            r.cells[i].paragraphs[0].paragraph_format.space_after = Pt(0)
    return t


def ecrire(p, texte, taille=None, gras=False, couleur=None, italique=False):
    r = p.add_run(texte)
    r.bold, r.italic = gras, italique
    if taille:
        r.font.size = Pt(taille)
    if couleur:
        r.font.color.rgb = W.rgb(couleur)
    return r


def para(parent, texte='', taille=None, gras=False, couleur=None, apres=4, avant=0, align=None, italique=False, premier=False):
    """Ajoute un paragraphe (dans un document ou une cellule) ; premier=True réutilise le paragraphe vide d'une cellule."""
    p = parent.paragraphs[0] if premier else parent.add_paragraph()
    if texte:
        ecrire(p, texte, taille, gras, couleur, italique)
    p.paragraph_format.space_after, p.paragraph_format.space_before = Pt(apres), Pt(avant)
    if align:
        p.alignment = {'centre': AL.CENTER, 'droite': AL.RIGHT}[align]
    return p


def image(p, chemin, largeur, texte_alt=''):
    pic = p.add_run().add_picture(chemin, width=Cm(largeur))
    pr = pic._inline.docPr
    pr.set('descr', texte_alt)
    return pic


def image_max(p, chemin, largeur, hauteur, alt=''):
    from PIL import Image
    with Image.open(chemin) as im:
        w, h = im.size
    return image(p, chemin, min(largeur, hauteur * w / h), alt)


def filet(doc, couleur=TURQ, taille=12, apres=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after, p.paragraph_format.space_before = Pt(apres), Pt(0)
    p.paragraph_format.line_spacing = Pt(3)
    b = OxmlElement('w:pBdr')
    x = OxmlElement('w:bottom')
    for a, v in (('val', 'single'), ('sz', str(taille)), ('space', '1'), ('color', couleur)):
        x.set(qn('w:' + a), v)
    b.append(x)
    p._p.get_or_add_pPr().append(b)
    return p


def espace(doc, pts=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(pts)
    return p


def nouvelle_page(doc):
    """Saut de page sans paragraphe vide visible en haut de la page suivante."""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(1)
    p.add_run().add_break(WD_BREAK.PAGE)


def signet(p, nom):
    i = str(abs(hash(nom)) % 100000)
    a, b = OxmlElement('w:bookmarkStart'), OxmlElement('w:bookmarkEnd')
    a.set(qn('w:id'), i)
    a.set(qn('w:name'), nom)
    b.set(qn('w:id'), i)
    p._p.insert(1 if p._p.pPr is not None else 0, a)
    p._p.append(b)


def lien(p, texte, cible, taille=None, gras=False):
    h = OxmlElement('w:hyperlink')
    h.set(qn('w:anchor'), cible)
    r = p.add_run(texte)
    r.bold = gras
    r.font.color.rgb = W.rgb(BLEU)
    if taille:
        r.font.size = Pt(taille)
    h.append(r._r)
    p._p.append(h)
    return r


def titre_page(doc, icone, surtitre, titre, statut=None, niveau=1, cible=None):
    """Bandeau d'ouverture : pictogramme, surtitre, message, repère de lecture, filet turquoise."""
    t = grille(doc, [1.9, 15.1], marge=(20, 60))
    c = t.rows[0].cells
    c[0].vertical_alignment = c[1].vertical_alignment = VA.CENTER
    image(c[0].paragraphs[0], V.icone_png(icone), 1.45)
    p = para(c[1], premier=True, apres=0)
    ecrire(p, surtitre, 10.5, True, TURQ_F)
    if statut:
        lib, coul, forme = statut
        ecrire(p, '      %s ' % forme, 10.5, True, coul)
        ecrire(p, lib, 10, True, GRIS)
    h = c[1].add_paragraph(style='Heading %d' % niveau)
    h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(0), Pt(0)
    h.paragraph_format.line_spacing = 1.0
    ecrire(h, titre, 18 if len(titre) < 44 else 15 if len(titre) < 58 else 13.5, True)
    if cible:
        signet(h, cible)
    filet(doc, apres=12)
    return t


def tuiles(doc, items, colonnes=3, largeur=17.0, taille=22):
    """Chiffres clés : [(valeur, libellé, comparaison, forme, couleur)] avec un filet turquoise en tête."""
    for k0 in range(0, len(items), colonnes):
        t = grille(doc, [largeur / colonnes] * colonnes, 1, marge=(40, 130))
        for k, it in enumerate(items[k0:k0 + colonnes]):
            v, lib, comp = it[:3]
            c = t.rows[0].cells[k]
            bord(c, left=(TURQ, 24))
            p = para(c, premier=True, apres=1)
            ecrire(p, v, taille, True, BLEU)
            if len(it) > 3 and it[3]:
                ecrire(p, '  ' + it[3], 12, True, it[4])
            para(c, lib, 9.5, True, apres=1)
            if comp:
                para(c, comp, 9, couleur=GRIS, apres=0)
        espace(doc, 13)


def encadre(doc, titre, lignes, icone='question', couleur=TURQ, largeur=17.0, taille=10.5):
    """Encadré à filet gauche épais, avec pictogramme : questions, conseils, points d'attention."""
    t = grille(doc, [1.6, largeur - 1.6], marge=(150, 150))
    a, b = t.rows[0].cells
    bord(a, left=(couleur, 36), top=(LIGNE, 4), bottom=(LIGNE, 4))
    bord(b, top=(LIGNE, 4), bottom=(LIGNE, 4), right=(LIGNE, 4))
    image(a.paragraphs[0], V.icone_png(icone), 0.95)
    para(b, titre, taille + 1, True, BLEU, premier=True, apres=5)
    for k, l in enumerate(lignes):
        p = para(b, apres=5 if k < len(lignes) - 1 else 0)
        p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(.35), Cm(-.35)
        ecrire(p, '•  ', taille, True, TURQ_F)
        ecrire(p, l, taille)
    espace(doc, 10)
    return t


def puces(parent, lignes, taille=10.5, apres=6, premier=False):
    for k, l in enumerate(lignes):
        p = para(parent, apres=apres, premier=premier and k == 0)
        p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(.4), Cm(-.4)
        ecrire(p, '•  ', taille, True, TURQ_F)
        ecrire(p, l, taille)


def lignes_a_ecrire(cell, n, hauteur=17):
    for k in range(n):
        p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(hauteur)
        b = OxmlElement('w:pBdr')
        x = OxmlElement('w:bottom')
        for a, v in (('val', 'dotted'), ('sz', '6'), ('space', '1'), ('color', 'A9B2C1')):
            x.set(qn('w:' + a), v)
        b.append(x)
        # chaque paragraphe garde son propre filet
        y = OxmlElement('w:between')
        for a, v in (('val', 'dotted'), ('sz', '6'), ('space', '1'), ('color', 'A9B2C1')):
            y.set(qn('w:' + a), v)
        b.append(y)
        p._p.get_or_add_pPr().append(b)


def paysage(doc, marge=1.5):
    """Ouvre une section en paysage ; portrait() revient au format normal."""
    from docx.enum.section import WD_ORIENT, WD_SECTION
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    s.orientation, s.page_width, s.page_height = WD_ORIENT.LANDSCAPE, Cm(29.7), Cm(21)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(marge)
    return s


def portrait(doc):
    from docx.enum.section import WD_ORIENT, WD_SECTION
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    s.orientation, s.page_width, s.page_height = WD_ORIENT.PORTRAIT, Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2)
    s.top_margin = s.bottom_margin = Cm(1.8)
    return s


def pied(doc, texte):
    for k, sec in enumerate(doc.sections):
        sec.footer_distance = Cm(0.8)
        if k:
            sec.footer.is_linked_to_previous = True
    W.pied(doc, texte)
