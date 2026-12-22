# SPEC — ABS autonome — v1.3.0

Statut : version 1.0.0
Date : 22/12/2026


**En cinq lignes.** Un fichier par département, qui s'ouvre d'un double-clic dans le navigateur, sans installation, sans compte et sans IA. La commune choisit son nom : elle obtient son diagnostic, ses cartes et ses documents modifiables. Elle ajoute ses propres chiffres, qui ne quittent jamais son poste. Elle relit, complète, enregistre son travail et présente son analyse en conseil d'administration. Les données publiques sont préparées une fois par an par celui qui publie l'outil.

## 1. Le besoin en une phrase
Une commune qui n'a ni statisticien ni budget d'étude doit pouvoir produire seule un diagnostic social sérieux, et y mettre ce qu'elle sait de son terrain.

## 2. Utilisateurs et situation actuelle
- **Qui** : agents et élus de CCAS et de CIAS, secrétaires généraux de mairie ; aisance informatique variable.
- **Ouverture** : diffusion publique d'un fichier, sans service en ligne ni compte.
- **Volume** : une analyse par mandat, puis des mises à jour annuelles ; pic en 2027 (échéance du 31/12/2027).
- **Appels vers l'extérieur** : aucun. Toutes les données publiques sont dans le fichier.
- **Gain visé** : le diagnostic chiffré sans prestataire. À mesurer avec des communes volontaires : temps passé, analyse présentée ou non, étude évitée ou non.

## 3. Parcours principal
1. Ouvrir le fichier de son département et choisir sa commune (ou son intercommunalité).
2. Lire le diagnostic : dix thèmes, chiffres, graphiques, cartes, phrases simples, raison de chaque « n.d. ».
3. Télécharger le tableur modèle, le remplir avec les chiffres du CCAS, l'importer.
4. Vérifier l'aperçu : ce qui est reconnu, ce qui manque, ce qui est refusé et pourquoi.
5. Retenir ou écarter les sujets, corriger les phrases, ajouter les observations de terrain.
6. Produire les documents : rapport et cahier de concertation (Word), synthèse pour les élus, présentation (PowerPoint), données (Excel).
7. Enregistrer son dossier de travail dans un fichier, pour le reprendre ou le transmettre.

## 4. Règles de gestion
- **RG-01** — Aucune donnée ne sort du poste : l'outil n'envoie rien et fonctionne sans connexion.
- **RG-02** — Aucune IA : les phrases viennent de règles écrites, identiques pour toutes les communes.
- **RG-03** — Chaque chiffre porte sa source et son année ; les chiffres de la commune sont marqués « donnée locale ».
- **RG-04** — Chaque « n.d. » est suivi de sa raison.
- **RG-05** — Un écart avec le département est un sujet à examiner, jamais une conclusion.
- **RG-06** — L'import n'accepte que des totaux (ex. « 42 aides alimentaires en 2026 »). Un fichier avec une ligne par personne, ou des colonnes de type nom, date de naissance ou adresse, est refusé avec une explication.
- **RG-07** — Un total local inférieur à 5 est affiché « moins de 5 » dans les documents.
- **RG-08** — Une donnée locale complète les données publiques ; elle ne les remplace jamais.
- **RG-09** — Tant que la commune n'a pas relu, les documents portent « Version de travail ».
- **RG-10** — L'outil affiche la date de ses données et prévient au-delà de quinze mois.
- **RG-11** — Une commune se trouve par son nom, son code postal ou son code Insee ; les deux codes sont affichés, et l'écran dit que l'adresse de la page contient le code Insee.

## 5. Données
- **Dans le fichier** : les mêmes indicateurs publics que les kits, pour toutes les communes du département, avec les contours pour les cartes.
- **Importées par la commune** : demandes et refus d'aide par type et par année, domiciliations, logements sociaux demandés, portage de repas, registre canicule (effectif), aides des associations, résultats d'un questionnaire, liste d'équipements, découpage par quartier si la commune le connaît.
- **Format d'import** : tableur modèle fourni (Excel ou CSV), avec un exemple rempli.
- **Stockage** : fichier de travail enregistré par l'utilisateur sur son poste.
- **Sensibilité** : aucune donnée personnelle, par construction (RG-06 et RG-07).

## 6. Format retenu et pourquoi
Un fichier HTML autonome par département : rien à installer, donc pas d'accord informatique à obtenir pour une petite mairie. Un programme à installer serait bloqué sur beaucoup de postes. Un site en ligne demanderait un hébergement, un support et des garanties.
Navigateurs visés : Edge, Firefox et Chrome récents. Accessibilité (RGAA) dès la conception. Aide intégrée : tutoriel et exemple rempli.

## 7. Critères d'acceptation
- **CA-01** — Sur un échantillon de communes, tous les chiffres sont identiques à ceux de `abs.py collecter`.
- **CA-02** — L'outil fonctionne réseau coupé et n'émet aucune requête.
- **CA-03** — Un fichier nominatif d'essai (fictif) est refusé.
- **CA-04** — Un agent qui ne connaît pas l'outil produit sa synthèse en moins d'une heure, sans aide.
- **CA-05** — Les documents Word et PowerPoint s'ouvrent et se modifient normalement.

## 8. Hors périmètre
Animation de la concertation, enquêtes auprès des habitants, données nominatives, évaluation de l'action du CCAS, comparaison ou classement des CCAS entre eux.

## 9. Cas particuliers
- Mayotte n’est pas couverte : la plupart des sources ne la publient pas.
- Paris est à la fois une commune et un département : elle est comparée à la France.
- Une intercommunalité peut aussi être choisie comme territoire principal (CIAS).
