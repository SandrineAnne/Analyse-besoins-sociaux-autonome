# ABS autonome : l'analyse des besoins sociaux, faite par la commune elle-même

<p align="center">
<a href="https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/"><img src="https://sandrineanne.github.io/images/boutons/commune.png" width="200" alt="Trouver ma commune, sans compte"></a>
<a href="https://sandrineanne.github.io/#telecharger-besoins-sociaux"><img src="https://sandrineanne.github.io/images/boutons/telecharger.png" width="200" alt="Télécharger, pour s'en servir sans internet"></a>
<a href="https://sandrineanne.github.io/mettre-a-jour/#besoins-sociaux"><img src="https://sandrineanne.github.io/images/boutons/mettre-a-jour.png" width="200" alt="Mettre à jour, pas à pas, sans rien casser"></a>
<a href="https://sandrineanne.github.io/ecrire/?outil=besoins-sociaux"><img src="https://sandrineanne.github.io/images/boutons/aide.png" width="200" alt="Poser une question sur une carte postale"></a>
</p>

<p align="center"><b>Première visite ici ?</b> Rien à comprendre, rien à casser, pas de compte à créer. <a href="https://sandrineanne.github.io/premiere-visite/">GitHub, en deux minutes</a></p>

[![Le diagnostic social de votre commune est déjà prêt. Un panneau d’entrée de ville sert de champ de recherche, à côté d’une carte de France où chaque touche de couleur est une commune](images/couverture.png)](https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/)

### [➜ Trouver ma commune](https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/)

> 🟢 **Utilisable dès maintenant.** Le diagnostic de 34 857 communes est prêt. Aucun centre d'action sociale ne l'a encore éprouvé : on cherche le premier volontaire, café non fourni.
>
> Un défaut, une idée ? [Écrire une carte postale](https://sandrineanne.github.io/ecrire/?outil=besoins-sociaux), sans compte, ou [ouvrir un ticket](https://github.com/SandrineAnne/Analyse-besoins-sociaux-autonome/issues) (compte GitHub gratuit nécessaire) : une correction peut arriver le jour même. [Ce que veut dire cet état](https://sandrineanne.github.io/#ou-en-sont-les-outils).
>
> **Déjà téléchargé ?** [Le mettre à jour, pas à pas](https://sandrineanne.github.io/mettre-a-jour/#besoins-sociaux). Rien d'urgent, rien à casser : l'ancien fichier reste là, et le travail se garde.
>
> **DSI, OPSN, intercommunalité ?** [L'installer chez soi, ou le refaire à son nom](https://sandrineanne.github.io/reprendre/#besoins-sociaux).

Chaque centre communal ou intercommunal d'action sociale (CCAS, CIAS) doit présenter une **analyse des besoins sociaux** à son conseil d'administration **avant le 31 décembre 2027**. **Cet outil est pensé pour les petites communes, celles qui n'ont ni bureau d'études, ni statisticien.**

Ici, le diagnostic est déjà prêt pour **34 857 communes et 1 249 intercommunalités**. Il reste à y mettre ce que les chiffres ne disent pas.

## Ce que fait la commune
1. Elle tape son nom et lit son diagnostic : dix thèmes, des phrases simples, des cartes, des comparaisons.
2. Elle ajoute ses propres chiffres, à l'écran ou par un tableur.
3. Elle garde, corrige ou écarte chaque sujet.
4. Elle télécharge ses documents, tous modifiables : rapport, synthèse pour les élus, cahier de concertation, présentation, données.

![Page « Aînés » de Lussac-les-Châteaux : trois chiffres clés, des comparaisons et une carte](images/1-diagnostic.webp)

### Ce qui sort de l'outil
Les documents de Lussac-les-Châteaux, 2 263 habitants. Partout, **le rouge, c'est la commune ; le jaune, c'est ce qui se débat**.

| ![Synthèse pour les élus](images/page-synthese.webp) | ![Rapport complet](images/page-rapport.webp) | ![Cahier de concertation](images/page-cahier.webp) |
|---|---|---|
| **Synthèse pour les élus** : une feuille recto verso | **Rapport** : une page par thème | **Cahier de concertation** : à remplir en réunion |

![Diapositive : chiffre clé en grand, comparaisons, propositions à débattre sur fond jaune et carte](images/page-presentation.webp)

## Trois principes
- **Aucune IA dans l'outil.** Les phrases viennent de règles écrites, identiques pour toutes les communes. L'IA (Claude) a servi à le fabriquer.
- **Rien n'est envoyé.** Le navigateur bloque toute connexion depuis l'outil. Il fonctionne sans internet. Les fichiers qui ressemblent à une liste de personnes sont refusés.
- **Un écart n'est pas une conclusion.** C'est un sujet à examiner avec les partenaires. La loi demande cette concertation, et aucun outil ne la remplace.

## Vous accompagnez plusieurs communes ?
Département, intercommunalité, agence d'ingénierie : la méthode complète est dans [`skill/ingenierie-abs-departement`](skill/ingenierie-abs-departement). Vous y mettez votre nom, votre logo, vos couleurs et vos partenaires. Elle marche **avec n'importe quel assistant IA, ou sans**, en ligne de commande. La mise à jour annuelle est décrite pas à pas.

## Où en est ce projet
**Utilisable dès maintenant, et publié à titre personnel : cet outil n'engage aucune institution.**

- **Vérifié :** les 100 fichiers s'ouvrent sans erreur ni connexion ; chaque valeur absente est accompagnée de sa raison ; parcours complet testé dans Chromium et Firefox.
- **Rejoué à chaque modification :** les règles de calcul et le parcours complet, par un robot. [![Essais](https://github.com/SandrineAnne/Analyse-besoins-sociaux-autonome/actions/workflows/essais.yml/badge.svg)](https://github.com/SandrineAnne/Analyse-besoins-sociaux-autonome/actions/workflows/essais.yml)
- **Pas encore vérifié :** l'usage par de vrais CCAS, l'ouverture dans Word et PowerPoint, l'accessibilité (aucun audit).
- **Limites :** Mayotte est absente, faute de données publiées. Paris est comparée à la France. Une petite commune a beaucoup de « non disponible » : c'est la protection des personnes.

Un retour, une erreur, une idée ? Ouvrez une [discussion ou un signalement](https://github.com/SandrineAnne/Analyse-besoins-sociaux-autonome/issues) (compte GitHub gratuit nécessaire), sans jamais y mettre de donnée sur une personne.

## Utiliser hors ligne
Ouvrez le fichier de votre département dans [`departements/`](departements), téléchargez-le, puis ouvrez-le d'un double-clic. Un lien direct vers une commune : ajoutez `#` et son code Insee (pas son code postal) à l'adresse, par exemple [`abs-86-vienne.html#86140`](https://sandrineanne.github.io/Analyse-besoins-sociaux-autonome/departements/abs-86-vienne.html#86140).

## Données et licence
Carte d'accueil : part des 65 ans ou plus par commune (Insee, recensement 2023) ; la taille de chaque point suit la superficie de la commune.

Données publiques préparées le 22 décembre 2026 : Insee, CNAF, DARES, DREES, ARS, FINESS, Annuaire Santé, SSMSI, ADEME, Éducation nationale, CNSA, DGFiP, Cerema, data·inclusion et d'autres. Chaque document cite ses sources. Contrôlez les chiffres avant de les diffuser.

Code : [EUPL 1.2](LICENSE). Données : Licence Ouverte 2.0.
