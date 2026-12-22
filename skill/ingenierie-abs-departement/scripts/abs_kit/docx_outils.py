"""Petits outils python-docx : styles, tableaux colorés, encadrés, sauts de page."""
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

ACCENT = '1B3A6B'
GRIS = '5F6273'


def rgb(h):
    return RGBColor.from_string(h.upper())


def document(accent=ACCENT, police='Arial'):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.orientation = WD_ORIENT.PORTRAIT
    for m in ('left_margin', 'right_margin'):
        setattr(sec, m, Cm(2))
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
    st = doc.styles
    n = st['Normal']
    n.font.name = police
    n.font.size = Pt(11)
    n.element.rPr.rFonts.set(qn('w:eastAsia'), police)
    n.paragraph_format.space_after = Pt(4)
    n.paragraph_format.line_spacing = 1.12
    for niveau, taille in ((1, 18), (2, 14), (3, 12)):
        h = st['Heading %d' % niveau]
        h.font.name = police
        h.font.size = Pt(taille)
        h.font.bold = True
        h.font.color.rgb = rgb(accent)
        h.element.rPr.rFonts.set(qn('w:eastAsia'), police)
        h.paragraph_format.space_before = Pt(14 if niveau == 1 else 10)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
    for nom in ('List Bullet', 'List Number'):
        st[nom].font.name = police
        st[nom].font.size = Pt(11)
    return doc


def ombrer(cellule, couleur):
    tcPr = cellule._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), couleur)
    tcPr.append(shd)


def bordures(table, couleur='D9DCE5', taille=4):
    tbl = table._tbl
    tblPr = tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for bord in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + bord)
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), str(taille))
        e.set(qn('w:color'), couleur)
        b.append(e)
    tblPr.append(b)


def marges_cellule(table, haut=80, gauche=100):
    tblPr = table._tbl.tblPr
    m = OxmlElement('w:tblCellMar')
    for cote, v in (('top', haut), ('bottom', haut), ('left', gauche), ('right', gauche)):
        e = OxmlElement('w:' + cote)
        e.set(qn('w:w'), str(v))
        e.set(qn('w:type'), 'dxa')
        m.append(e)
    tblPr.append(m)


def repeter_entete(ligne):
    trPr = ligne._tr.get_or_add_trPr()
    e = OxmlElement('w:tblHeader')
    e.set(qn('w:val'), 'true')
    trPr.append(e)


def texte_cellule(cellule, texte, gras=False, taille=9.5, couleur=None, align=None, italique=False):
    cellule.text = ''
    p = cellule.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    if align == 'droite':
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == 'centre':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(str(texte))
    r.bold = gras
    r.italic = italique
    r.font.size = Pt(taille)
    if couleur:
        r.font.color.rgb = rgb(couleur)
    return p


def tableau(doc, entetes, lignes, largeurs=None, accent=ACCENT, taille=9.5, aligns=None):
    t = doc.add_table(rows=1, cols=len(entetes))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordures(t)
    marges_cellule(t)
    for i, h in enumerate(entetes):
        c = t.rows[0].cells[i]
        ombrer(c, accent)
        texte_cellule(c, h, gras=True, taille=taille, couleur='FFFFFF', align=(aligns or [None] * len(entetes))[i])
    repeter_entete(t.rows[0])
    for k, ligne in enumerate(lignes):
        rangee = t.add_row()
        rangee._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))  # une ligne ne se coupe jamais entre deux pages
        cells = rangee.cells
        for i, v in enumerate(ligne):
            if isinstance(v, dict):
                texte_cellule(cells[i], v.get('t', ''), gras=v.get('gras', False), taille=taille, couleur=v.get('couleur'),
                              align=(aligns or [None] * len(entetes))[i], italique=v.get('italique', False))
                if v.get('fond'):
                    ombrer(cells[i], v['fond'])
            else:
                texte_cellule(cells[i], v, taille=taille, align=(aligns or [None] * len(entetes))[i])
            if k % 2 == 1 and not (isinstance(v, dict) and v.get('fond')):
                ombrer(cells[i], 'F5F6FA')
    if largeurs:
        t.autofit = False
        tblPr = t._tbl.tblPr
        lay = OxmlElement('w:tblLayout')
        lay.set(qn('w:type'), 'fixed')
        tblPr.append(lay)
        for i, w in enumerate(largeurs):
            t.columns[i].width = Cm(w)
        for row in t.rows:
            for i, w in enumerate(largeurs):
                row.cells[i].width = Cm(w)
    return t


def encadre(doc, titre, lignes, fond='EEF3FB', bord=ACCENT):
    t = doc.add_table(rows=1, cols=1)
    bordures(t, bord, 6)
    marges_cellule(t, 120, 160)
    c = t.rows[0].cells[0]
    ombrer(c, fond)
    c.text = ''
    p = c.paragraphs[0]
    r = p.add_run(titre)
    r.bold = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = rgb(bord)
    for l in lignes:
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(2)
        rr = q.add_run('• ' + l)
        rr.font.size = Pt(10)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def tuiles(doc, items, colonnes=4, accent=ACCENT):
    """Chiffres clés : [(valeur, libellé, comparaison)]."""
    lignes = (len(items) + colonnes - 1) // colonnes
    t = doc.add_table(rows=lignes, cols=colonnes)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordures(t, 'FFFFFF', 12)
    marges_cellule(t, 100, 110)
    for k, (v, lib, comp) in enumerate(items):
        c = t.rows[k // colonnes].cells[k % colonnes]
        ombrer(c, 'EEF3FB')
        c.text = ''
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(v)
        r.bold = True
        r.font.size = Pt(17)
        r.font.color.rgb = rgb(accent)
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(0)
        rr = q.add_run(lib)
        rr.font.size = Pt(8.5)
        rr.bold = True
        if comp:
            s = c.add_paragraph()
            s.paragraph_format.space_after = Pt(0)
            rs = s.add_run(comp)
            rs.font.size = Pt(8)
            rs.font.color.rgb = rgb(GRIS)
    for row in t.rows:
        for c in row.cells:
            c.width = Cm(17 / colonnes)
    return t


def saut(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def puce(doc, texte, gras_debut=None, taille=None):
    p = doc.add_paragraph(style='List Bullet')
    if gras_debut:
        r = p.add_run(gras_debut)
        r.bold = True
        if taille:
            r.font.size = Pt(taille)
    r = p.add_run(texte)
    if taille:
        r.font.size = Pt(taille)
    p.paragraph_format.space_after = Pt(2)
    return p


def pied(doc, texte):
    for sec in list(doc.sections)[:1]:
        p = sec.footer.paragraphs[0]
        p.text = ''
        r = p.add_run(texte)
        r.font.size = Pt(8)
        r.font.color.rgb = rgb(GRIS)
        p.add_run('   ·   page ').font.size = Pt(8)
        run = p.add_run()
        for tag, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
            if tag:
                f = OxmlElement('w:fldChar')
                f.set(qn('w:fldCharType'), tag)
                run._r.append(f)
            else:
                it = OxmlElement('w:instrText')
                it.set(qn('xml:space'), 'preserve')
                it.text = txt
                run._r.append(it)
        run.font.size = Pt(8)
