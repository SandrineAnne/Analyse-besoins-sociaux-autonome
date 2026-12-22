#!/usr/bin/env python3
"""ABS clef en main : collecte des données publiques, analyse, livrables, vérification.

Exemples :
  python3 abs.py menu                                       (questions simples, sans rien connaître des commandes)
  python3 abs.py chercher "Lussac-les-Châteaux" --dep 86
  python3 abs.py tout --insee 86140 --sortie "ABS Lussac-les-Châteaux" --organisation organisation.json
  python3 abs.py verifier --dossier "ABS Lussac-les-Châteaux"
  python3 abs.py livrables --dossier "ABS Lussac-les-Châteaux" --formats rapport,synthese,html
  python3 abs.py liste --dep 86 --sortie communes_concernees.csv
  python3 abs.py lot --dep 86 --sortie kits --organisation organisation.json
"""
import argparse
import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _k, _x in enumerate(sys.argv):  # les couleurs doivent être connues avant de charger les modules
    if _x == '--organisation' and _k + 1 < len(sys.argv):
        os.environ['ABS_ORGANISATION'] = os.path.abspath(sys.argv[_k + 1])

from abs_kit import geo, collecte, analyse, livrables, verification, marque  # noqa: E402


def _lire(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def _ecrire(p, o):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(o, f, ensure_ascii=False, indent=1)


def cmd_chercher(a):
    for c in geo.chercher(a.nom, a.dep):
        print('%s  %-35s dép. %s  %s hab. (population municipale)' % (c['code'], c['nom'], c['codeDepartement'], c.get('population')))


def cmd_collecter(a):
    os.makedirs(a.sortie, exist_ok=True)
    d = collecte.collecter(a.insee)
    d = analyse.analyser(d)
    _ecrire(os.path.join(a.sortie, 'donnees.json'), d)
    pr = os.path.join(a.sortie, 'redaction.json')
    jet = analyse.premier_jet(d)
    _ecrire(os.path.join(a.sortie, 'redaction_premier_jet.json'), jet)
    if not os.path.exists(pr) or a.ecraser:
        _ecrire(pr, jet)
        print('Premier jet de rédaction écrit : %s (à relire)' % pr)
    else:
        print('redaction.json existe déjà : conservé (premier jet dans redaction_premier_jet.json).')
    n = len(d['indicateurs'])
    nd = sum(1 for i in d['indicateurs'] if i['valeurs'].get('COM') is None)
    print('%d indicateurs, dont %d non diffusés pour la commune. Enjeux repérés : %s' % (n, nd, ', '.join(d['analyse']['enjeux']) or 'aucun écart marqué'))
    if d['erreurs']:
        print('Sources indisponibles : %s' % '; '.join('%s (%s)' % (k, v[:90]) for k, v in d['erreurs'].items()))
    return d


def cmd_livrables(a):
    d = _lire(os.path.join(a.dossier, 'donnees.json'))
    r = _lire(os.path.join(a.dossier, 'redaction.json'))
    formats = tuple(x.strip() for x in a.formats.split(',')) if a.formats else livrables.FORMATS
    appui = _lire(a.appui) if getattr(a, 'appui', None) else None
    if getattr(a, 'organisation', None):
        appui = dict(marque.appui(marque.lire(a.organisation)), **(appui or {}))
    faits = livrables.produire(d, r, a.dossier, formats, accent=a.accent.lstrip('#').upper(), appui=appui)
    for f in faits:
        print('Livrable : %s' % f)
    return faits


def cmd_verifier(a):
    d = _lire(os.path.join(a.dossier, 'donnees.json'))
    r = _lire(os.path.join(a.dossier, 'redaction.json'))
    al = verification.verifier(d, r)
    if not al:
        print('Vérification : tous les nombres de la rédaction se retrouvent dans les données.')
    else:
        print('Vérification : %d nombre(s) introuvable(s) dans les données, à justifier ou corriger :' % len(al))
        for x in al:
            print('  - [%s] %s  →  %s' % (x['ou'], x['nombre'], x['phrase']))
    return al


def cmd_tout(a):
    cmd_collecter(a)
    a.dossier = a.sortie
    al = cmd_verifier(a)
    cmd_livrables(a)
    return al


def cmd_liste(a):
    """Communes d'un département tenues à un CCAS (population municipale ≥ 1 500, à confirmer avec la population totale légale)."""
    lignes = []
    for c in geo.communes_departement(a.dep):
        p = c.get('population') or 0
        if p >= a.seuil - 150:
            lignes.append({'code': c['code'], 'commune': c['nom'], 'population_municipale': p,
                           'statut': 'CCAS obligatoire' if p >= a.seuil else 'proche du seuil : vérifier la population totale légale'})
    lignes.sort(key=lambda x: -x['population_municipale'])
    if a.sortie:
        with open(a.sortie, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0].keys()), delimiter=';')
            w.writeheader()
            w.writerows(lignes)
    for l in lignes:
        print('%s  %-35s %7d  %s' % (l['code'], l['commune'], l['population_municipale'], l['statut']))
    print('%d communes.' % len(lignes))


def cmd_lot(a):
    """Toutes les communes d'un département tenues à un CCAS : un dossier par commune, puis un index."""
    os.makedirs(a.sortie, exist_ok=True)
    com = [c for c in geo.communes_departement(a.dep) if (c.get('population') or 0) >= a.seuil]
    base = [sys.executable, os.path.abspath(__file__), 'tout'] + (['--organisation', os.path.abspath(a.organisation)] if a.organisation else []) + (['--formats', a.formats] if a.formats else [])

    def un(c):
        d = os.path.join(a.sortie, 'ABS ' + c['nom'].replace('/', '-'))
        r = subprocess.run(base + ['--insee', c['code'], '--sortie', d], capture_output=True, text=True)
        print('%s %s' % ('fait  ' if r.returncode == 0 else 'ÉCHEC ', c['nom']), flush=True)
        jet = _lire(os.path.join(d, 'redaction.json')) if r.returncode == 0 else {}
        return {'code': c['code'], 'commune': c['nom'], 'population': c.get('population'), 'etat': 'premier jet à relire' if r.returncode == 0 else 'échec : ' + r.stderr.strip()[-200:],
                'sujets': ' ; '.join(e['titre'] for e in jet.get('enjeux', []))}
    with ThreadPoolExecutor(a.paralleles) as ex:
        L = list(ex.map(un, com))
    with open(os.path.join(a.sortie, 'index.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['code', 'commune', 'population', 'etat', 'sujets'], delimiter=';')
        w.writeheader()
        w.writerows(L)
    print('%d communes, %d échec(s). Index : %s' % (len(L), sum(x['etat'].startswith('échec') for x in L), os.path.join(a.sortie, 'index.csv')))


def cmd_menu(a):
    """Trois questions, sans rien connaître des commandes."""
    print('Analyse des besoins sociaux : préparer les documents d\'une commune.')
    trouves = []
    while not trouves:
        trouves = geo.chercher(input('Nom de la commune : ').strip(), input('Numéro du département (facultatif) : ').strip() or None)[:9]
        if not trouves:
            print('Aucune commune trouvée, recommencez.')
    for k, c in enumerate(trouves, 1):
        print('  %d. %s (%s), %s habitants' % (k, c['nom'], c['codeDepartement'], c.get('population')))
    n = input('Votre choix [1] : ').strip() or '1'
    c = trouves[max(1, min(len(trouves), int(n) if n.isdigit() else 1)) - 1]
    org = 'organisation.json' if os.path.exists('organisation.json') else ''
    org = input('Fichier de l\'organisation (Entrée : %s) : ' % (org or 'aucun')).strip() or org
    sortie = 'ABS ' + c['nom']
    subprocess.run([sys.executable, os.path.abspath(__file__), 'tout', '--insee', c['code'], '--sortie', sortie] + (['--organisation', org] if org else []), check=True)
    print('\nLes documents sont dans le dossier « %s ». Ils portent « Version de travail » : relisez-les avant de les diffuser.' % sortie)


def main():
    p = argparse.ArgumentParser(description='Analyse des besoins sociaux (ABS) clef en main, à partir des données publiques.')
    s = p.add_subparsers(dest='cmd', required=True)
    x = s.add_parser('chercher')
    x.add_argument('nom')
    x.add_argument('--dep')
    x.set_defaults(f=cmd_chercher)
    for nom, f in (('collecter', cmd_collecter), ('tout', cmd_tout)):
        x = s.add_parser(nom)
        x.add_argument('--insee', required=True)
        x.add_argument('--sortie', required=True)
        x.add_argument('--ecraser', action='store_true', help='remplacer redaction.json par le premier jet')
        x.add_argument('--formats', default='')
        x.add_argument('--accent', default='1B3A6B')
        x.add_argument('--appui', help='fichier JSON de l’organisme d’appui (voir references/appui.md)')
        x.add_argument('--organisation', help='nom, logo, couleurs et actions de l’organisation (assets/organisation-modele.json)')
        x.set_defaults(f=f)
    x = s.add_parser('livrables')
    x.add_argument('--dossier', required=True)
    x.add_argument('--formats', default='')
    x.add_argument('--accent', default='1B3A6B')
    x.add_argument('--appui', help='fichier JSON de l’organisme d’appui (sinon appui.json du dossier)')
    x.add_argument('--organisation', help='nom, logo, couleurs et actions de l’organisation (assets/organisation-modele.json)')
    x.set_defaults(f=cmd_livrables)
    x = s.add_parser('verifier')
    x.add_argument('--dossier', required=True)
    x.set_defaults(f=cmd_verifier)
    x = s.add_parser('liste')
    x.add_argument('--dep', required=True)
    x.add_argument('--seuil', type=int, default=1500)
    x.add_argument('--sortie')
    x.set_defaults(f=cmd_liste)
    x = s.add_parser('lot')
    x.add_argument('--dep', required=True)
    x.add_argument('--sortie', required=True)
    x.add_argument('--seuil', type=int, default=1500)
    x.add_argument('--paralleles', type=int, default=3)
    x.add_argument('--formats', default='')
    x.add_argument('--organisation')
    x.set_defaults(f=cmd_lot)
    x = s.add_parser('menu')
    x.set_defaults(f=cmd_menu)
    a = p.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
