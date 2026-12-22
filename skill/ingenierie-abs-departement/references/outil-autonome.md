# Outil autonome : un fichier par département

La commune ouvre le fichier, choisit son nom, lit son diagnostic, ajoute ses totaux, relit et télécharge ses documents. Aucun envoi, aucun compte, aucune IA. Règles et choix : `outil/SPEC.md`.

## Fabriquer
```
export ABS_NATIONAL=/chemin/abs-2026          # dossier de travail, 2 Go avec le cache
export ABS_CACHE=$ABS_NATIONAL/cache
python3 scripts/national/telecharger.py       # dix minutes environ ; relancer s'il reste des échecs
python3 scripts/national/preparer.py --organisation organisation.json 86
python3 scripts/national/controler.py
python3 outil/build/assembler.py --donnees "$ABS_NATIONAL/paquets" --organisation organisation.json --sortie sortie 86
```
Sans numéro de département, toute la France est fabriquée (100 fichiers, environ 210 Mo).

Le nom, le logo, les partenaires et les actions ne s'affichent que dans vos départements. Les couleurs valent pour tous les fichiers assemblés avec cette option.

## Vérifier
- `node --test outil/tests/regles.test.js` : une règle, un test.
- `python3 -m pytest outil/tests` (avec Playwright) : parcours complet, sans réseau ; `ABS_NAVIGATEUR=firefox` pour l'autre navigateur.
- À la main : une petite commune, une grande, une intercommunalité. Ouvrir chaque document dans Word et PowerPoint.

## Transmettre
Par une page de téléchargement ou un partage. Certaines messageries bloquent les fichiers `.html`. Conseiller d'enregistrer le fichier avant de l'ouvrir. Réponses aux questions courantes : `outil/docs/support.md`.

## Limites connues
- Mayotte absente. Paris comparée à la France, sans carte. Pas de détail par arrondissement.
- Zonages de santé de Paris, Lyon et Marseille : classés par arrondissement, donc absents du fichier national à l'échelle de la ville.
- Équipements et établissements : présence recensée, pas qualité ni places disponibles.
- Accessibilité : conçue pour le clavier et les lecteurs d'écran, mais sans audit RGAA ; l'outil affiche « non conforme ».
