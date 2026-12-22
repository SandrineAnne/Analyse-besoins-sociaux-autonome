# Kit préparé par un organisme d'appui (département, intercommunalité, agence)

Quand l'analyse est préparée par un autre organisme que le CCAS, puis remise au CCAS qui se l'approprie, `organisation.json` décrit cet appui (option `--organisation`, modèle : `assets/organisation-modele.json`). Pour ajouter des actions propres à une commune, placer `appui.json` dans le dossier « ABS <Commune> » (modèle : `assets/appui-commune-modele.json`). Sans ces fichiers, les documents sont ceux d'un CCAS qui fait son analyse seul.

## Champs (tous facultatifs)
| Champ | Effet dans les livrables |
|---|---|
| `organisme`, `offre` | nom de l'organisme et de son offre, repris dans le chapitre « L'appui de … » du rapport, la synthèse, la page web et la présentation |
| `logo` | chemin d'une image (PNG ou JPG) : couverture, cartes, page web ; jamais déformée. Sans logo, rien n'est affiché |
| `mention` | ligne portée en couverture et en pied de page (« Réalisé avec l'appui de … ») |
| `actions_commune`, `actions_epci`, `actions_departement` | actions de l'organisme qui touchent la commune, son intercommunalité, tout le territoire ; chacune `{titre, detail, theme}`. Triées selon les enjeux repérés. Ne citer que des actions publiques (délibérations, rapports publiés) |
| `note_actions` | origine et degré de validation des actions (« en cours de validation par les directions ») |
| `titre_accompagnement`, `accompagnement` | titre et puces de l'encadré « Comment utiliser ce kit » (rapport, synthèse, page web) |
| `titre_diapo` | titre de la diapositive consacrée à l'appui |
| `contact` | phrase sur qui a préparé le kit et à qui s'adresser |
| `donnees_a_fournir` | données non publiques que l'organisme peut transmettre sur demande : `{quoi, qui, pourquoi}` ; reprises en priorité 2 dans la fiche « à compléter » |
| `a_faire` | points propres à la commune : `{quoi, priorite}` (1 indispensable, 2 utile, 3 pour aller plus loin), ex. CCAS absent de l'annuaire |

## Deux postures, à choisir avec l'utilisateur
- **Kit à s'approprier** (l'organisme ne se déplace pas) : `accompagnement` décrit l'usage du kit en autonomie ; `contact` dit ce qui peut être demandé, sans promettre de rendez-vous.
- **Kit présenté** (l'organisme vient le présenter) : `accompagnement` décrit les étapes communes (réunion de lancement, concertation, restitution) et `contact` donne l'interlocuteur.

## Fiche « à compléter » (`completer`)
Produite pour chaque commune à partir des données et de l'appui : ce qu'il reste à faire avant la présentation au conseil d'administration, classé par priorité (concertation, données d'activité du CCAS, relecture des enjeux, délibération ; indicateurs non diffusés ; petits effectifs ; contrat de ville si quartier prioritaire ; erreurs de collecte ; données de l'organisme ; actualisation à l'été 2027). Le rapport la reprend en annexe D, la page web en section. Être transparent : tout ce qui manque y figure, rien n'est présenté comme fait.
