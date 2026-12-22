"""Assemble un fichier HTML par département : page + code + bibliothèques + données.
   python3 build/assembler.py --donnees <dossier des paquets> --sortie <dossier> [45 28 …]
   --organisation organisation.json : couleurs et mention de l'organisation (facultatif)"""
import argparse, base64, io, json, pathlib, re, sys, unicodedata, zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import marque  # noqa: E402
RACINE = pathlib.Path(__file__).resolve().parent.parent
CODE = ['coeur/nombres.js', 'coeur/rubriques.js', 'coeur/confidentialite.js', 'coeur/donnees.js', 'coeur/local.js', 'coeur/projet.js', 'ui/dessins.js', 'ui/visuels.js', 'ui/cartes.js',
        'documents/images.js', 'documents/word.js', 'documents/tableur.js', 'documents/diaporama.js', 'ui/aide.js', 'ui/appli.js']
CREDIT = 'outil libre, licence EUPL 1.2'


def lire(p):
    return (RACINE / 'src' / p).read_text(encoding='utf-8')


def nom_fichier(dep, nom):
    s = ''.join(c for c in unicodedata.normalize('NFD', nom) if unicodedata.category(c) != 'Mn')
    return 'ABS autonome - %s %s.html' % (dep, re.sub(r"[^A-Za-z0-9 -]", ' ', s))


def gabarit():
    v = (RACINE / 'VERSION').read_text().strip()
    code = '\n'.join(lire(f) for f in CODE)
    if "APP_VERSION = '%s'" % v not in code:
        sys.exit('Arrêt : APP_VERSION (src/ui/appli.js) ne correspond pas au fichier VERSION.')
    code = code.replace('@@VERSION@@', v)
    html = lire('page.html')
    pem = {'css': lire('prise-en-main/prise-en-main.css'), 'js': lire('prise-en-main/prise-en-main.js')}
    for s, t in ((code, '</script'), (lire('bibliotheques/bibliotheques.min.js'), '</script'), (pem['js'], '</script')):
        if t in s.lower():
            sys.exit('Arrêt : un script contient « </script », incompatible avec un fichier unique.')
    html = html.replace('<link rel="stylesheet" href="prise-en-main/prise-en-main.css">', '<style data-module="prise-en-main">\n%s\n</style>' % pem['css'])
    html = html.replace('<script src="prise-en-main/prise-en-main.js"></script>', '<script data-module="prise-en-main">\n%s\n</script>' % pem['js'])
    for a, b in (('/*@@STYLE@@*/', lire('ui/style.css')), ('/*@@BIBLIOTHEQUES@@*/', lire('bibliotheques/bibliotheques.min.js')), ('/*@@CODE@@*/', code)):
        if html.count(a) != 1:
            sys.exit('Arrêt : repère %s introuvable.' % a)
        html = html.replace(a, b)
    return html.replace('</body>', '<script type="text/plain" id="licences">\n%s\n</script>\n</body>' % lire('bibliotheques/LICENCES.txt').replace('</', '< /'))


def paquet(d):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        i = zipfile.ZipInfo('donnees.json', (2020, 1, 1, 0, 0, 0))
        i.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(i, json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    return base64.b64encode(b.getvalue()).decode()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--donnees', required=True); p.add_argument('--sortie', required=True); p.add_argument('--organisation'); p.add_argument('deps', nargs='*')
    a = p.parse_args()
    out = pathlib.Path(a.sortie); out.mkdir(parents=True, exist_ok=True)
    o = marque.lire(a.organisation) if a.organisation else {}
    g = marque.remplacer(gabarit(), marque.couleurs(o)) if o.get('couleurs') else gabarit()
    total = 0
    for f in sorted(pathlib.Path(a.donnees).glob('*.json')):
        if (a.deps and f.stem not in a.deps) or f.stem == '976':
            continue
        d = json.loads(f.read_text(encoding='utf-8'))
        d['credit'] = o.get('credit') or CREDIT
        h = g.replace('@@DEP@@', '%s (%s)' % (d['dep']['nom'], d['dep']['code'])).replace('@@PAQUET@@', paquet(d))
        c = out / nom_fichier(d['dep']['code'], d['dep']['nom'])
        c.write_text(h, encoding='utf-8'); total += c.stat().st_size
        if a.deps:
            print(c.name, round(c.stat().st_size / 1e6, 1), 'Mo')
    print(len(list(out.glob('*.html'))), 'fichiers,', round(total / 1e6), 'Mo')


if __name__ == '__main__':
    main()
