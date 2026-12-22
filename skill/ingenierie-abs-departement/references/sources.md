# Sources de données

Toutes publiques, sans clé d'accès, sous Licence ouverte Etalab 2.0. Les réponses sont mises en cache dans `~/.cache/abs-kit` (variable `ABS_CACHE` pour changer de dossier) : une ABS refaite repart du cache pendant 30 jours.

| Source | Accès | Contenu utilisé | Échelles | Millésime (déc. 2026) |
|---|---|---|---|---|
| Insee — recensement (« dossier complet ») | API Melodi `api.insee.fr/melodi` | population, âges, ménages, familles, logement, emploi, chômage, diplômes | commune, EPCI, département, France | 2023 (comparaison 2017) |
| Insee — Filosofi | Melodi `DS_FILOSOFI_CC` | niveau de vie médian, taux de pauvreté, déciles, composition du revenu | idem (France métropolitaine) | 2023 |
| Insee — populations légales | Melodi `DS_POPULATIONS_REFERENCE` | population totale (seuil de 1 500 habitants) | commune, département, France | en vigueur |
| Insee — état civil | Melodi `DS_ETAT_CIVIL_*_COMMUNES` | naissances, décès | toutes | dernière année publiée (souvent provisoire) |
| Insee — base permanente des équipements | Melodi `DS_BPE` | France services, centres sociaux, accueil du jeune enfant, personnes âgées, handicap, hébergement, santé | toutes | 2025 |
| CNAF | `data.caf.fr` (Opendatasoft) | allocataires, personnes couvertes, RSA, prime d'activité, aides au logement, bas revenus (QF < 400 €), parents isolés, 60 ans ou plus | commune (EPCI, département et France = sommes des communes) | décembre de l'année N-2 |
| CNAF — Onape | `data.caf.fr` `txcouv_pe_*` | taux de couverture en accueil du jeune enfant | commune, EPCI, département, France | N-2 |
| DREES | fichiers APL (`data.drees.solidarites-sante.gouv.fr`) | accessibilité potentielle localisée : médecins généralistes, infirmiers, kinésithérapeutes, dentistes, sages-femmes | commune ; agrégats pondérés par la population standardisée | 2024 |
| ARS (DataSanté) | zonages des professionnels de santé libéraux (`data.gouv.fr`, jeu 69bd265e2545e17d2d65fd37, fichier `t-zonages-com.csv`) | catégorie réglementaire de chaque commune pour les médecins généralistes (ZIP, ZAC), infirmiers, kinésithérapeutes, sages-femmes, dentistes, orthophonistes, avec la date de l'arrêté | commune | mise à jour continue (déc. 2026) ; certains arrêtés datent de 2020 |
| Éducation nationale | `data.education.gouv.fr` (`fr-en-ips-ecoles-ap2022`, `fr-en-ips-colleges-ap2023`) | indice de position sociale (IPS) des écoles et collèges | établissement | dernière rentrée publiée (écoles 2024-2025, collèges 2025-2026) |
| ANCT / Caisse des Dépôts | `opendata.caissedesdepots.fr` | quartiers prioritaires 2024 | commune de rattachement | 2024 |
| DILA | `api-lannuaire.service-public.gouv.fr` | CCAS, CIAS, France services | commune | courant |
| geo.api.gouv.fr | API | code Insee, EPCI, communes membres | — | courant |

## Limites à rappeler dans les documents
- **Recensement** : chiffres moyens sur cinq années d'enquête ; le chômage « au sens du recensement » est déclaratif et plus élevé que le chômage au sens du BIT.
- **Filosofi 2023** : aucun revenu publié en dessous de 100 personnes ; taux de pauvreté publié à partir de 2 000 personnes, avec au moins 11 ménages pauvres et 11 non pauvres ; déciles et composition du revenu non publiés sous le département (retirés des documents) ; la comparaison nationale porte sur la France métropolitaine.
- **CAF** : effectifs arrondis, petits effectifs masqués ; les sommes EPCI/département/France n'additionnent que les communes diffusées. Seul le régime général est couvert (pas la MSA).
- **Effectifs faibles** : en dessous de 20 (50 pour une évolution), la valeur est montrée sans être comparée.
- **BPE** : compte des équipements, pas des places ni des heures d'ouverture.
- **IPS** : la moyenne communale est une moyenne simple des écoles publiques, sans pondération par les effectifs.
- **QPV** : un quartier à cheval sur plusieurs communes n'est rattaché qu'à une commune dans le fichier.

## Si une source ne répond pas
La collecte continue et note la source dans `erreurs`. Les indicateurs correspondants manquent et le rapport le signale. Relancer plus tard (le cache garde ce qui a réussi), ou faire tourner la commande depuis un poste qui accède à ces adresses. Ne jamais compléter une valeur manquante de mémoire.

## Mettre à jour les millésimes
Rien à changer en général : la collecte prend la dernière année publiée (Melodi, CAF, APL). Si un éditeur renomme un jeu (ex. `fr-en-ips-ecoles-ap2022`), corriger l'identifiant dans `scripts/abs_kit/autres.py` ou `melodi.py`.

## Sources complémentaires (module `ouvertes.py`)
| Producteur | Jeu | Ce qui est tiré | Échelle | Millésime |
|---|---|---|---|---|
| DARES / France Travail | inscrits par commune (`dares_defm_communales-brutes`, API) | demandeurs d'emploi A, B, C : total, moins de 25 ans, 50 ans ou plus, évolution sur 4 ans | commune, sommes EPCI, département ; France hors lignes « NA » (totaux) | trimestriel (2025-T4) |
| CNAF | taux de couverture des prestations légales (`txcouv_pl_com/epci/dep/nat`) | population couverte par l'AAH et l'AEEH | commune à France | publié arrondi à l'unité : écart signalé à partir de 2 points |
| SSMSI (Intérieur) | base communale de la délinquance enregistrée (parquet) + base départementale | violences physiques intrafamiliales pour 1 000 habitants | commune (non diffusé si effectif faible), département, France | annuel (2025) |
| ADEME | DPE logements existants (`dpe03existant`, API data-fair) | part des étiquettes F ou G parmi les DPE réalisés depuis 07/2021 | commune (≥ 100 DPE pour comparer), EPCI, département, France | continu |
| Agence du numérique en santé | Annuaire Santé RPPS (fichier personne-activité, ~800 Mo, résumé une fois) | professionnels par lieu d'exercice : médecins généralistes (libéraux ou salariés d'un centre/maison de santé), infirmiers, kinés, dentistes, sages-femmes, orthophonistes, psychologues libéraux | commune ; personnes distinctes au département et en France | quotidien |
| Assurance Maladie | démographie des professionnels de santé libéraux | part des médecins généralistes de 60 ans ou plus | département, France | annuel |
| FINESS | établissements géolocalisés + équipements sociaux et médico-sociaux | liste nominative des structures par thème ; places d'hébergement pour personnes âgées et de SSIAD | commune, sommes EPCI, département, France | semestriel |
| Cerema / DGFiP | LOVAC (communes, départements, France) | logements privés vacants depuis plus de 2 ans, en % du parc privé ; remplace la vacance du recensement dans le repérage | commune (secret sous 11 logements), EPCI si le secret touche moins de 10 % du parc, département, France | édition 2026 (situation au 1er janvier 2025) |
| Insee | trajets domicile-travail (Melodi `DS_RP_NAVETTES_PRINC`) | actifs travaillant dans leur commune ; actifs allant travailler en voiture (repères) | toutes | 2023 |
| Ecolab | ménages en précarité énergétique logement | part des ménages : **repère seulement** (voir plus bas) | commune, EPCI, département, France métropolitaine | 2022 (et 2021) |
| Sirene | API Recherche d'entreprises, natures juridiques 7361 (CCAS) et 7367 (CIAS) | existence et état du CCAS, CIAS de l'intercommunalité | commune | courant |
| DGFiP | balances comptables des établissements publics locaux | comptes du CCAS sur trois exercices : dépenses, aides versées, personnel, réceptions, associations, participation de la commune | CCAS | 2025 |
| data·inclusion | services d'insertion (parquet) | services d'insertion et d'accès aux droits par commune et thématique, avec la structure porteuse (sans contact nominatif) | commune | hebdomadaire |

Les gros fichiers sont mis en cache dans `ABS_CACHE/ouvertes`. Les indicateurs d'offre (professionnels, places, services) sont des repères (sens 0) : l'offre d'un bourg sert les communes voisines.

### Univers solidarites.data.gouv.fr (CNAF, DREES, CNSA)
| Producteur | Jeu | Ce qui est tiré | Échelle |
|---|---|---|---|
| CNAF | `s_ben_iris_f`, `s_ben_qpv_f`, `ndur_s_qf_400_iris_f`, `ndur_s_qf_400_qpv_f` | allocataires, RSA, prime d'activité, aides au logement et part des très bas revenus par quartier (IRIS) et par quartier prioritaire | infra-communal (communes découpées en IRIS, communes avec QPV) |
| DREES | indicateurs sociaux départementaux (ISD : personnes âgées, handicap, protection de l'enfance, insertion et minima sociaux) | 16 repères (APA, PCH, ASE, minima sociaux, CSS, jeunes non insérés, impayés d'énergie…) | département et France |
| CNSA | prix d'hébergement et tarifs dépendance des EHPAD (tous les fichiers publiés, la dernière mise à jour l'emporte) | prix de journée (chambre seule) et habilitation à l'aide sociale des EHPAD de l'intercommunalité | établissement |

Le rapport les affiche dans les compléments des thèmes (revenus, vieillissement, handicap, enfance, insertion, logement). Si le dossier contient un fichier « … - carte.png », le rapport l'insère en tête du portrait social.

### Règles propres à ces ajouts
- **Précarité énergétique** : le producteur signale l'indicateur « en cours de revue ». Entre 2021 et 2022, certaines communes passent de 27 % à 6 % des ménages. Ne jamais en faire un enjeu ni en déduire une évolution ; afficher les deux années.
- **Une seule mesure par phénomène dans le repérage** : la vacance de plus de 2 ans remplace la vacance totale ; les étiquettes F et G remplacent l'ancienneté des logements dès que la commune compte 100 diagnostics.
- **Comptes du CCAS** : ce sont des montants, pas des besoins. Ne pas classer ni comparer les CCAS entre eux. Un zéro signifie que la dépense n'est pas dans le budget du CCAS : la commune peut la porter. Comptes d'aide : 65133, 65134, 65138 (M57), 6561, 6562, 6568 (M14), selon la table de transposition officielle.
- **Existence du CCAS** : le répertoire Sirene et les comptes font foi, pas l'annuaire Service-public (il manque des CCAS actifs).

### Vérifier la fraîcheur
Avant une série de kits, comparer chaque millésime au dernier publié. Attention aux jeux renommés : l'IPS des collèges a changé de fichier en 2023, et l'ancien reste en ligne avec des chiffres figés. Pour relire les fichiers quotidiens ou hebdomadaires (Annuaire Santé, data·inclusion), vider `ABS_CACHE/ouvertes`.
