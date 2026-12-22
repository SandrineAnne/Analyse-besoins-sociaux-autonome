# Ingénierie locale de l'analyse des besoins sociaux (ABS)

Pour les départements, intercommunalités et agences d'ingénierie qui veulent aider leurs communes à faire **elles-mêmes** leur analyse des besoins sociaux, sans prestataire.

## Ce que vous pouvez offrir à vos communes
- **Un outil autonome** : un fichier par département, qui s'ouvre d'un double-clic. La commune choisit son nom, lit son diagnostic, ajoute ses chiffres, télécharge ses documents Word, PowerPoint et Excel. Hors ligne, sans compte, sans IA.
- **Des kits préparés** : les mêmes documents, relus par vous pour une commune donnée.

Les deux utilisent le même moteur et les mêmes données publiques (Insee, CAF, DARES, DREES, ARS, FINESS…).

## Commencer
| Vous êtes | Faites |
|---|---|
| sans assistant IA | `pip install -r scripts/requirements.txt`, puis `python3 scripts/abs.py menu` |
| avec un assistant qui lit les fichiers | ouvrez ce dossier et demandez : « lis AGENTS.md et prépare l'ABS de … » |
| avec un assistant à « skills » | installez le dossier tel quel : `SKILL.md` est à la racine |
| avec une simple conversation IA | `PROMPT-SYSTEME.md` |

Ensuite : `references/organiser-l-offre.md` (qui fait quoi, combien de temps, par où commencer).

## Ce que cela ne fait pas
La concertation avec les partenaires, les données propres au CCAS, l'interprétation. Mayotte n'est pas couverte par l'outil autonome : la plupart des sources ne la publient pas.

## Avant de diffuser
Lisez `references/conformite.md` : avis à demander, accessibilité, données personnelles, licences.

## Origine et licence
Conçu au sein d'une collectivité territoriale pour ses propres communes, puis ouvert à toutes. Fabriqué avec l'aide d'une IA (Claude), qui n'est nécessaire ni pour l'utiliser ni pour le mettre à jour.

Code : [EUPL 1.2](LICENSE), la licence publique de l'Union européenne. Les améliorations redistribuées restent sous la même licence. Bibliothèques embarquées : `outil/src/bibliotheques/LICENCES.txt`. Données : Licence Ouverte 2.0 (Etalab), sources citées dans chaque document. Fourni sans garantie : contrôlez les chiffres avant de les diffuser.
