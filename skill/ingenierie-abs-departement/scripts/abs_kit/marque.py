"""Marque de l'organisation : couleurs et appui, lus dans organisation.json. Sans fichier, couleurs neutres et aucun logo."""
import json
import os
import re
import sys

DEFAUT = {'principale': '0B2545', 'accent': 'E39B00', 'accent_fonce': '1F6F5C'}
CHAMPS = ('organisme', 'offre', 'mention', 'actions_departement', 'note_actions', 'titre_accompagnement', 'accompagnement', 'contact', 'donnees_a_fournir')


def contraste(h):
    """Contraste d'une couleur sur fond blanc (WCAG) : 4,5 au moins pour du texte."""
    v = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        v.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 1.05 / (0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2] + 0.05)


def lire(chemin):
    with open(chemin, encoding='utf-8') as f:
        o = json.load(f)
    o['_dossier'] = os.path.dirname(os.path.abspath(chemin))
    return o


def couleurs(o):
    c = dict(DEFAUT)
    for k, v in ((o or {}).get('couleurs') or {}).items():
        v = str(v).lstrip('#').upper()
        if k not in c or not re.fullmatch('[0-9A-F]{6}', v):
            sys.exit('organisation.json : couleur « %s » illisible (six caractères, ex. 0B2545).' % k)
        c[k] = v
    for k in ('principale', 'accent_fonce'):
        if contraste(c[k]) < 4.5:
            sys.exit('organisation.json : la couleur « %s » (%s) est trop claire pour du texte (contraste %.1f, il faut 4,5).' % (k, c[k], contraste(c[k])))
    return c


def remplacer(texte, c):
    for k, v in DEFAUT.items():
        texte = re.sub(v, c[k], texte, flags=re.I)
    return texte


def appui(o):
    """Partie « appui » d'organisation.json, dans la forme attendue par les livrables ; partenaires et pistes remplacent ceux par défaut."""
    a = {k: o[k] for k in CHAMPS if o.get(k)}
    if o.get('logo'):
        a['logo'] = os.path.join(o['_dossier'], o['logo'])
    from . import contenus
    if o.get('partenaires'):
        contenus.PARTENAIRES[:] = o['partenaires']
    contenus.PISTES.update(o.get('pistes') or {})
    return a


# Les couleurs sont lues au chargement (variable ABS_ORGANISATION, posée par abs.py) : tous les modules s'en servent.
_O = lire(os.environ['ABS_ORGANISATION']) if os.environ.get('ABS_ORGANISATION') else {}
C = couleurs(_O)
NOMS_DEP = {str(k): v for k, v in (_O.get('noms_departements') or {}).items()}
PRINCIPALE, ACCENT, ACCENT_FONCE = C['principale'], C['accent'], C['accent_fonce']
