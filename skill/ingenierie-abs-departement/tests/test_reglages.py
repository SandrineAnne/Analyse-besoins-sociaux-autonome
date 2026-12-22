"""Réglages de l'organisation et neutralité des textes. Lancer : python3 -m pytest tests"""
import json
import os
import pathlib
import re
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'scripts'))
from abs_kit import clair, format as F, marque  # noqa: E402


def lancer(o, tmp_path):
    f = tmp_path / 'organisation.json'
    f.write_text(json.dumps(o), encoding='utf-8')
    return subprocess.run([sys.executable, '-c', 'from abs_kit import maquette; print(maquette.BLEU)'], capture_output=True, text=True, env=dict(os.environ, ABS_ORGANISATION=str(f), PYTHONPATH=str(R / 'scripts')))


def test_couleurs_appliquees(tmp_path):
    assert lancer({'couleurs': {'principale': '#7e1e3e'}}, tmp_path).stdout.strip() == '7E1E3E'


def test_couleur_illisible_refusee(tmp_path):
    r = lancer({'couleurs': {'principale': 'FFE000'}}, tmp_path)
    assert r.returncode != 0 and 'trop claire' in r.stderr


def test_nom_du_departement():
    d = {'territoires': {'DEP': {'code': '86', 'nom': 'Vienne'}}}
    assert clair.le_dep(d) == 'le département'
    clair.NOMS_DEP['86'] = 'la Vienne'
    assert clair.le_dep(d) == 'la Vienne' and clair._tout('la Vienne') == 'toute la Vienne'
    clair.NOMS_DEP.clear()


def test_grammaire():
    assert [F.de_(x) for x in ('Amilly', 'Le Mans', 'Les Ulis', 'Gien')] == ['d’Amilly', 'du Mans', 'des Ulis', 'de Gien']


def test_modele_d_organisation_complet():
    o = json.loads((R / 'assets/organisation-modele.json').read_text(encoding='utf-8'))
    assert o['organisme'] and o['departements'] and marque.couleurs(o)


def test_aucune_marque_dans_les_textes_produits():
    for p in list((R / 'scripts').rglob('*.py')) + list((R / 'outil/src').rglob('*.js')) + list((R / 'assets').glob('*.json')):
        t = p.read_text(encoding='utf-8')
        assert not re.search(r'Cap Loiret|Département du Loiret|CD45', t), p
