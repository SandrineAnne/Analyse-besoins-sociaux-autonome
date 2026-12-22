# Contrat d'entrée — abs-autonome

Version documentée : 1.2.0

| Entrée | Produite par | Format attendu (version, colonnes clés) | Fichier exemple | Si le format change |
|---|---|---|---|---|
| Paquet de données d'un département | `scripts/national/preparer.py` | JSON, `format: 1` ; `dep`, `com`, `int`, `meta`, `epci`, `contours` | `tests/donnees/paquet-essai.json` | augmenter `format` ; l'outil refuse un format inconnu |
| Chiffres de la commune | la commune, à partir du tableur modèle | .xlsx ou .csv, 15 Mo au plus ; « Rubrique » puis une colonne par année ; feuilles Questionnaire, Quartiers, Acteurs, Observations | `tests/donnees/chiffres-commune.csv` | une ligne inconnue devient une rubrique ajoutée ; rien de reconnu : E-IMPORT-05 |
| Travail enregistré | l'outil | JSON, `outil: abs-autonome`, `format: 1` | `tests/donnees/travail-exemple.json` | version plus récente refusée (E-REPRISE-02) |
| Logo | la commune | PNG ou JPG, 2 Mo au plus | `tests/donnees/logo-exemple.png` | autre format refusé (E-LOGO-01) |
