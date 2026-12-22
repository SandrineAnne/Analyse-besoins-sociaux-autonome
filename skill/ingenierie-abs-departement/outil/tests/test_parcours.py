"""Parcours complet dans un vrai navigateur, sans réseau : tableur rempli et importé, fichier nominatif refusé, documents ouverts, travail repris."""
import functools, io, os, pathlib, re, subprocess, sys, tempfile, zipfile
R = pathlib.Path(__file__).resolve().parent.parent
T = pathlib.Path(tempfile.mkdtemp(prefix='abs_essai_'))


@functools.lru_cache(None)
def page_essai():
    d = T / 'paquets'; d.mkdir(exist_ok=True)
    (d / '45.json').write_bytes((R / 'tests/donnees/paquet-essai.json').read_bytes())
    subprocess.run([sys.executable, str(R / 'build/assembler.py'), '--donnees', str(d), '--sortie', str(T / 'html')], check=True, capture_output=True)
    return next((T / 'html').glob('*.html'))


class Essai:
    def __init__(self, largeur=1300, navigateur=None):
        navigateur = navigateur or os.environ.get('ABS_NAVIGATEUR', 'chromium')
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.b = getattr(self.pw, navigateur).launch()
        self.c = self.b.new_context(viewport={'width': largeur, 'height': 900}, accept_downloads=True)
        self.erreurs, self.appels = [], []
        self.p = self.c.new_page()
        self.p.on('console', lambda m: self.erreurs.append(m.text) if m.type == 'error' else None)
        self.p.on('pageerror', lambda x: self.erreurs.append(str(x)))
        self.p.on('request', lambda r: self.appels.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
        self.p.goto('file://' + str(page_essai()))
        self.p.wait_for_selector('#pem-accueil'); self.p.wait_for_timeout(300); self.p.keyboard.press('Escape')

    def __enter__(self): return self

    def __exit__(self, *a): self.b.close(); self.pw.stop()

    def commune(self, nom):
        self.p.fill('#cherche', nom); self.p.wait_for_timeout(80); self.p.click('#resultats button >> nth=0')

    def etape(self, n): self.p.click(f'#etapes [data-aller="{n}"]')

    def prendre(self, geste, nom):
        with self.p.expect_download(timeout=90000) as d: self.p.click(geste)
        f = T / nom; d.value.save_as(f); return f

    def donner(self, geste, fichier):
        with self.p.expect_file_chooser() as c: self.p.click(geste)
        c.value.set_files(str(fichier)); self.p.wait_for_function("document.querySelector('.msg') || document.getElementById('toast').textContent"); self.p.wait_for_timeout(300)


def test_parcours_complet_sans_reseau():
    import docx, openpyxl, pptx
    with Essai() as e:
        e.commune('gien'); e.etape(3)
        m = e.prendre('#modele', 'modele.xlsx')
        wb = openpyxl.load_workbook(m); f = wb['Activité']
        for l in f.iter_rows(min_row=2):
            if l[0].value == 'Demandes d’aide financière reçues': l[3].value, l[4].value, l[5].value = 120, 131, 180
            if l[0].value == 'Situations de violences intrafamiliales accompagnées': l[5].value = 3
        q = wb['Questionnaire']; q['A3'], q['B3'], q['C3'] = 'Savez-vous à qui vous adresser ?', 'non', 31
        o = wb['Observations']; o['A3'], o['B3'] = 'Logement et mobilité', 'Constat fictif : les demandes arrivent en octobre.'
        wb.save(T / 'rempli.xlsx')
        e.donner('#importer', T / 'rempli.xlsx')
        t = e.p.inner_text('.msg'); assert '2 rubriques' in t and '1 observation' in t and '1 réponse' in t, t
        assert e.p.input_value('[data-r="aides_demandees"][data-a="%s"]' % f['F1'].value) == '180'
        e.etape(5); z = zipfile.ZipFile(e.prendre('#tout', 'tout.zip'))
        noms = z.namelist(); assert len(noms) == 7, noms
        for n in noms:
            b = io.BytesIO(z.read(n))
            if n.endswith('.docx'):
                x = docx.Document(b); s = '\n'.join(p.text for p in x.paragraphs) + ''.join(p.text for t_ in x.tables for c in t_._cells for p in c.paragraphs)
                assert len(s) > 1500 and not re.search(r'undefined|NaN|\[object', s), n
                if 'rapport' in n:
                    pied = ''.join(p.text for s_ in x.sections for p in s_.footer.paragraphs)
                    assert 'donnée locale' in s and 'moins de 5' in s and 'version de travail' in pied
            elif n.endswith('.pptx'): assert len(pptx.Presentation(b).slides) >= 8
            elif n.endswith('.xlsx'):
                w = openpyxl.load_workbook(b); assert w.sheetnames[0] == 'Indicateurs' and 'moins de 5' in [c.value for r in w['Vos chiffres'].iter_rows() for c in r]
        s = e.prendre('#enregistrer', 'travail.json')
        assert not e.erreurs and not e.appels, (e.erreurs, e.appels)
    with Essai() as e:
        e.donner('#reprendre', s); e.etape(3)
        assert e.p.input_value('[data-r="aides_demandees"][data-a="%s"]' % f['F1'].value) == '180'


def test_fichiers_refuses():
    import openpyxl
    w = openpyxl.Workbook(); w.active.append(['Nom', 'Prénom', 'Aide 2026']); w.active.append(['FICTIF', 'Alix', 50]); w.save(T / 'noms.xlsx')
    (T / 'noms.csv').write_text('Bénéficiaire;Téléphone;2026\nAlix;0600000000;1\n', encoding='utf-8')
    (T / 'faux.xlsx').write_text('ceci n’est pas un tableur', encoding='utf-8'); (T / 'vide.csv').write_text('a;b\n1;2\n', encoding='utf-8')
    (T / 'autre.json').write_text('{"outil":"autre"}', encoding='utf-8')
    with Essai() as e:
        e.commune('gien'); e.etape(3)
        for f in ('noms.xlsx', 'noms.csv', 'faux.xlsx', 'vide.csv'):
            e.donner('#importer', T / f); assert e.p.query_selector('.msg.ko'), f
            if f.startswith('noms'): assert 'personne' in e.p.inner_text('.msg.ko').lower(), f
        assert not [x for x in e.p.query_selector_all('.saisie input') if x.input_value()]
        e.donner('#reprendre', T / 'autre.json'); assert e.p.query_selector('.msg.ko')
        assert not e.erreurs, e.erreurs


def test_petit_ecran_et_clavier():
    with Essai(largeur=390) as e:
        e.p.focus('#cherche'); e.p.keyboard.type('amil'); e.p.wait_for_timeout(100); e.p.keyboard.press('Tab')
        for _ in range(4):
            if e.p.evaluate("document.activeElement.closest('#resultats') !== null"): break
            e.p.keyboard.press('Tab')
        e.p.keyboard.press('Enter'); e.p.wait_for_timeout(100)
        for n in (2, 3, 4, 5):
            e.etape(n); assert e.p.evaluate('document.documentElement.scrollWidth') <= 391, 'débordement à l’étape %d' % n
        assert not e.erreurs, e.erreurs


def test_visite_guidee_jusqu_au_bout():
    with Essai() as e:
        e.p.click('button:has-text("Prise en main")'); e.p.click('#pem-accueil button:has-text("visite guidée")')
        vus = []
        for _ in range(20):
            e.p.wait_for_timeout(450); b = e.p.query_selector('#pem-bulle')
            if not b or not b.is_visible(): break
            vus.append(e.p.inner_text('#pem-titre-etape')); trou = e.p.query_selector('#pem-trou').bounding_box()
            assert len(vus) == 1 or trou['width'] > 20, 'étape sans cible : ' + vus[-1]
            e.p.click('#pem-suiv')
        assert len(vus) == 12, vus
        assert e.p.is_visible('#cherche') and not e.erreurs, e.erreurs


def test_lien_direct_vers_une_commune():
    with Essai() as e:
        q = e.c.new_page(); q.goto('file://' + str(page_essai()) + '#45155'); q.wait_for_selector('[data-aller="2"].p')
        assert q.input_value('#cherche') == 'Gien'
        q.goto('about:blank'); q.goto('file://' + str(page_essai()) + '#<img src=x>'); q.wait_for_selector('#cherche')
        assert q.input_value('#cherche') == ''
