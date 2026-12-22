# ABS autonome : l'analyse des besoins sociaux, faite par la commune elle-même

[![Tapez votre commune : son diagnostic social est déjà prêt](images/0-accueil.webp)](https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/)

### [➜ Trouver ma commune](https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/)

Chaque centre communal ou intercommunal d'action sociale (CCAS, CIAS) doit présenter une **analyse des besoins sociaux** à son conseil d'administration **avant le 31 décembre 2027**. Beaucoup de communes n'ont ni statisticien, ni budget d'étude.

Ici, le diagnostic est déjà prêt pour **34 857 communes et 1 249 intercommunalités**. Il reste à y mettre ce que les chiffres ne disent pas.

## Ce que fait la commune
1. Elle tape son nom et lit son diagnostic : dix thèmes, des phrases simples, des cartes, des comparaisons.
2. Elle ajoute ses propres chiffres, à l'écran ou par un tableur.
3. Elle garde, corrige ou écarte chaque sujet.
4. Elle télécharge ses documents, tous modifiables : rapport, synthèse pour les élus, cahier de concertation, présentation, données.

| | |
|---|---|
| ![Une page par thème](images/1-diagnostic.webp) | ![La synthèse pour les élus](images/2-synthese.webp) |
| **Une page par thème**, comparée au département et à la France | **La synthèse pour les élus** : une feuille recto verso |
| ![Ajouter ses chiffres](images/3-completer.webp) | ![Relire et choisir](images/4-relire.webp) |
| **Ses propres chiffres** (ici inventés) | **Ses mots, ses choix** : l'outil propose, la commune décide |

## Trois principes
- **Aucune IA dans l'outil.** Les phrases viennent de règles écrites, identiques pour toutes les communes. L'IA (Claude) a servi à le fabriquer.
- **Rien n'est envoyé.** Le navigateur bloque toute connexion depuis l'outil. Il fonctionne sans internet. Les fichiers qui ressemblent à une liste de personnes sont refusés.
- **Un écart n'est pas une conclusion.** C'est un sujet à examiner avec les partenaires. La loi demande cette concertation, et aucun outil ne la remplace.

## Vous accompagnez plusieurs communes ?
Département, intercommunalité, agence d'ingénierie : la méthode complète est dans [`skill/ingenierie-abs-departement`](skill/ingenierie-abs-departement). Vous y mettez votre nom, votre logo, vos couleurs et vos partenaires. Elle marche **avec n'importe quel assistant IA, ou sans**, en ligne de commande. La mise à jour annuelle est décrite pas à pas.

## Où en est ce projet
**Une démonstration, publiée à titre personnel pour montrer ce qui est possible. Elle n'engage aucune institution.**

- **Vérifié :** les 100 fichiers s'ouvrent sans erreur ni connexion ; chaque valeur absente est accompagnée de sa raison ; parcours complet testé dans Chromium et Firefox.
- **Pas encore vérifié :** l'usage par de vrais CCAS, l'ouverture dans Word et PowerPoint, l'accessibilité (aucun audit).
- **Limites :** Mayotte est absente, faute de données publiées. Paris est comparée à la France. Une petite commune a beaucoup de « non disponible » : c'est la protection des personnes.

Un retour, une erreur, une idée ? Ouvrez une [discussion ou un signalement](https://github.com/SandrineAnne/Analyse-besoins-sociaux-autonome/issues), sans jamais y mettre de donnée sur une personne.

## Utiliser hors ligne
Ouvrez le fichier de votre département dans [`departements/`](departements), téléchargez-le, puis ouvrez-le d'un double-clic. Un lien direct vers une commune : ajoutez `#` et son code Insee à l'adresse, par exemple [`abs-86-vienne.html#86066`](https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/departements/abs-86-vienne.html#86066).

## Données et licence
Données publiques préparées le 22 décembre 2026 : Insee, CNAF, DARES, DREES, ARS, FINESS, Annuaire Santé, SSMSI, ADEME, Éducation nationale, CNSA, DGFiP, Cerema, data·inclusion et d'autres. Chaque document cite ses sources. Contrôlez les chiffres avant de les diffuser.

Code : [EUPL 1.2](LICENSE). Données : Licence Ouverte 2.0.
