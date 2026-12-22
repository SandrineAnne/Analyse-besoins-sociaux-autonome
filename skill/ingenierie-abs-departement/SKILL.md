---
name: ingenierie-abs-departement
description: Aide un département, une intercommunalité ou une agence d'ingénierie à outiller ses communes pour l'analyse des besoins sociaux (ABS) obligatoire des CCAS et CIAS, sans prestataire. Produit des kits complets (rapport, synthèse, cahier de concertation, présentation, cartes) à partir de données publiques, ou un outil autonome hors ligne et sans IA pour toutes les communes. Déclencher pour toute demande d'ABS, de diagnostic social communal, d'offre d'ingénierie sociale aux communes, de mise à jour annuelle de l'outil ABS, partout en France.
---

# Ingénierie locale de l'analyse des besoins sociaux

L'analyse des besoins sociaux (ABS) est obligatoire pour chaque CCAS et chaque CIAS (CASF, art. R. 123-1). Pour le mandat ouvert en mars 2026, elle est présentée au conseil d'administration **avant le 31 décembre 2027**. Cette skill permet à un département (ou une intercommunalité, une agence d'ingénierie) d'aider toutes ses communes à la faire elles-mêmes.

**L'IA est facultative.** Tout le calcul, toutes les cartes et tous les documents viennent de scripts. L'assistant IA apporte une seule chose : relire et réécrire les textes avec les mots du territoire.

## Règles qui ne se discutent pas
- **Données publiques et agrégées uniquement.** Ne jamais demander, recevoir ni écrire d'information sur une personne.
- **Aucun chiffre inventé.** Chaque nombre vient des données ; `abs.py verifier` le contrôle. Une valeur absente reste « n.d. », avec sa raison.
- **Un écart est un sujet à examiner, jamais une conclusion.** Aucun mot qui stigmatise un quartier ou un groupe. Aucun classement des communes ou des CCAS.
- **La concertation reste à faire** : la loi demande un diagnostic établi avec les partenaires. Le dire à chaque remise.
- **Un premier jet est un premier jet** : il porte « Version de travail » jusqu'à sa relecture par un humain.
- Dire ce qui n'a pas été vérifié.

## Choisir la voie
| Besoin | Voie | Où lire |
|---|---|---|
| Aider une commune, avec relecture | **Kit** : dix minutes de machine, puis relecture | ci-dessous |
| Préparer toutes les communes du département | **Lot** : `abs.py lot` | `references/organiser-l-offre.md` |
| Laisser les communes faire seules et ajouter leurs chiffres | **Outil autonome** : un fichier HTML par département, hors ligne, sans IA | `references/outil-autonome.md` |
| Mettre à jour les données chaque année | Trois commandes et un contrôle | `references/mise-a-jour-annuelle.md` |

En cas de doute, poser une seule question : « Voulez-vous préparer les documents pour les communes, ou leur donner un outil ? » Par défaut : l'outil, plus un kit relu pour les communes qui le demandent.

## 0. Régler l'organisation (une fois)
Copier `assets/organisation-modele.json` en `organisation.json` et le remplir : nom, offre, départements, logo, couleurs, partenaires, actions publiques. Une couleur trop claire est refusée (lisibilité). Aucune action non publiée, aucun nom de personne. Détail : `references/appui.md`.

`pip install -r scripts/requirements.txt` ; pour les images, `rsvg-convert` (paquet librsvg) ou `cairosvg` ; pour les PDF, LibreOffice.

## 1. Un kit pour une commune
1. `python3 scripts/abs.py chercher "<nom>" --dep <numéro>` donne le code Insee. Plusieurs réponses : demander laquelle.
2. `python3 scripts/abs.py collecter --insee <code> --sortie "ABS <Commune>"` écrit `donnees.json` et un premier jet `redaction.json`. La première fois, environ 1 Go est téléchargé, puis gardé. Une source en panne est signalée et n'arrête rien.
3. **Relire et réécrire** `redaction.json` selon `references/redaction.md` : 5 à 7 phrases de résumé, 3 à 5 sujets (titre qui énonce le message, constats chiffrés, proposition à débattre, piste à discuter), un titre et 2 ou 3 phrases par thème. Croiser les indicateurs au lieu de les aligner. Passer `statut` à « relu » **seulement quand un humain a validé**.
4. `python3 scripts/abs.py verifier --dossier "ABS <Commune>"` jusqu'à zéro alerte.
5. `python3 scripts/abs.py livrables --dossier "ABS <Commune>" --organisation organisation.json`.
6. Ouvrir la synthèse (une feuille recto verso), le cahier de concertation et quelques pages du rapport avant de remettre.
7. Remettre en disant : les sujets en une ligne chacun, ce qui manque, la concertation à mener, l'échéance.

Sans IA : `python3 scripts/abs.py menu` pose trois questions et produit tout ; la relecture se fait dans Word.

## 2. Plusieurs communes
`python3 scripts/abs.py lot --dep <numéro> --sortie kits --organisation organisation.json`. Compter plusieurs heures la première fois. Contrôler l'index, puis relire commune par commune.

## Contenu
| Dossier | Contenu |
|---|---|
| `scripts/abs.py` | `menu`, `chercher`, `liste`, `collecter`, `verifier`, `livrables`, `tout`, `lot` |
| `scripts/abs_kit/` | collecte, analyse, phrases, cartes, documents ; `marque.py` : couleurs et logo |
| `scripts/national/` | `telecharger.py`, `preparer.py`, `controler.py` : toute la France en une fois, pour l'outil autonome |
| `outil/` | code de l'outil autonome, tests, assemblage |
| `references/` | cadre légal, sources, indicateurs, rédaction, livrables, appui, organisation de l'offre, outil autonome, mise à jour, conformité |
| `assets/` | modèles à copier : organisation, actions d'une commune, rédaction relue |
| `tests/` | contrôles des réglages ; ceux de l’outil sont dans `outil/tests/` |
