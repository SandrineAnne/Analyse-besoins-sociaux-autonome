# Catalogue des indicateurs

Généré à partir d'une collecte réelle (décembre 2026). Chaque indicateur est calculé de la même façon pour la commune, l'intercommunalité, le département et la France.

**Sens** : + = une valeur plus haute signale plus de besoin ; − = une valeur plus basse signale plus de besoin ; 0 = contexte (pas de jugement).

## Démographie

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `pop` | Population (recensement) | habitants | 0 | RP | Population municipale du recensement. |
| `pop_legale` | Population totale légale | habitants | 0 | POPREF | Population totale en vigueur (municipale + comptée à part) : c’est elle qui fixe le seuil de 1 500 habitants. |
| `evol_pop` | Évolution annuelle de la population | % par an | 0 | RP | Taux de variation annuel moyen de la population. |
| `part_y_lt20` | Part des moins de 20 ans | % | 0 | RP | Part des moins de 20 ans dans la population. |
| `part_y_ge65` | Part des 65 ans ou plus | % | 0 | RP | Part des 65 ans ou plus dans la population. |
| `ind_vieil` | Indice de vieillissement | pour 100 jeunes | 0 | RP | Nombre de personnes de 65 ans ou plus pour 100 personnes de moins de 20 ans. |
| `natalite` | Taux de natalité | ‰ | 0 | EC | Naissances domiciliés en 2025 pour 1 000 habitants (population du recensement 2023). |
| `mortalite` | Taux de mortalité | ‰ | 0 | EC | Décès domiciliés en 2025 pour 1 000 habitants (population du recensement 2023). |

## Ménages et familles

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `menages` | Nombre de ménages | ménages | 0 | RP | Ménages (résidences principales). |
| `menages_seuls` | Ménages d’une seule personne | % | + | RP | Part des ménages composés d’une personne vivant seule. |
| `familles_mono` | Familles monoparentales | % des familles avec enfants | + | RP | Familles monoparentales parmi les familles avec enfant(s) de moins de 25 ans. |
| `familles_nomb` | Familles nombreuses (3 enfants ou plus) | % des familles avec enfants | 0 | RP | Familles avec 3 enfants ou plus de moins de 25 ans, parmi les familles avec enfants. |
| `alloc_mono` | Allocataires parents isolés | % des allocataires | + | CAF | Foyers allocataires composés d’un parent seul avec enfant(s) à charge. |
| `alloc_isoles` | Allocataires isolés sans enfant | % des allocataires | 0 | CAF | Foyers allocataires composés d’une personne seule sans enfant à charge. |

## Revenus et pauvreté

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `niveau_vie_median` | Niveau de vie médian | € par an | − | FILO | Revenu disponible par unité de consommation partageant la population en deux moitiés. |
| `taux_pauvrete` | Taux de pauvreté | % | + | FILO | Part des personnes vivant sous le seuil de pauvreté (60 % du niveau de vie médian national). |
| `d1` | Niveau de vie des 10 % les plus modestes (1er décile) | € par an | − | FILO | Niveau de vie au-dessous duquel se situent les 10 % les plus modestes. |
| `interdecile` | Écart de niveau de vie (rapport D9/D1) | rapport | + | FILO | Rapport entre le niveau de vie plancher des 10 % les plus aisés et le plafond des 10 % les plus modestes. |
| `part_prestations` | Part des prestations sociales dans le revenu | % | + | FILO | Part des prestations sociales (familiales, logement, minima sociaux) dans le revenu disponible. |
| `part_minima` | Part des minima sociaux dans le revenu | % | + | FILO | Part des minima sociaux dans le revenu disponible. |
| `part_pensions` | Part des pensions et retraites dans le revenu | % | 0 | FILO | Part des pensions, retraites et rentes dans le revenu disponible. |
| `allocataires` | Foyers allocataires de la CAF | foyers | 0 | CAF | Foyers percevant au moins une prestation de la CAF (régime général). |
| `couverture_caf` | Population couverte par la CAF | % des habitants | 0 | CAF | Personnes couvertes (allocataires, conjoints, enfants) rapportées à la population du recensement. |
| `alloc_qf400` | Allocataires à très bas revenus (quotient familial < 400 €) | % des allocataires | + | CAF | Foyers allocataires dont le quotient familial CAF est inférieur à 400 € par mois. |

## Emploi, insertion et formation

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `rsa` | Foyers bénéficiaires du RSA | pour 100 ménages | + | CAF | Foyers allocataires percevant le revenu de solidarité active, pour 100 ménages. Ménages : recensement 2023. |
| `ppa` | Foyers bénéficiaires de la prime d’activité | pour 100 ménages | + | CAF | Foyers allocataires percevant la prime d’activité, pour 100 ménages. Ménages : recensement 2023. |
| `evol_rsa` | Évolution des foyers au RSA | % | + | CAF | Variation du nombre de foyers bénéficiaires du RSA entre 2020-12 et 2024-12. |
| `chomage` | Taux de chômage des 15-64 ans | % | + | RP | Chômeurs au sens du recensement (déclaration des personnes) parmi les actifs de 15 à 64 ans. |
| `chomage_jeunes` | Taux de chômage des 15-24 ans | % | + | RP | Chômeurs de 15 à 24 ans parmi les actifs du même âge (recensement). |
| `activite` | Taux d’activité des 15-64 ans | % | − | RP | Actifs (en emploi ou au chômage) parmi les 15-64 ans. |
| `sans_diplome` | Personnes sans diplôme | % des 15 ans ou plus non scolarisés | + | RP | Personnes non scolarisées de 15 ans ou plus sans diplôme ou titulaires au plus du certificat d’études. |

## Logement et mobilité

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `aides_logement` | Foyers bénéficiaires d’une aide au logement | pour 100 ménages | + | CAF | Foyers percevant une aide au logement (APL, ALF, ALS), pour 100 ménages. Ménages : recensement 2023. |
| `proprietaires` | Ménages propriétaires | % des résidences principales | 0 | RP | Ménages propriétaires (statut d’occupation). |
| `locataires_prive` | Ménages locataires du parc privé | % des résidences principales | 0 | RP | Ménages locataires du parc privé (statut d’occupation). |
| `locataires_hlm` | Ménages locataires d’un logement social | % des résidences principales | 0 | RP | Ménages locataires d’un logement social (statut d’occupation). |
| `vacance` | Logements vacants | % des logements | repère si `vacance_2ans` est disponible, sinon + | RP | Part des logements inoccupés. |
| `sans_voiture` | Ménages sans voiture | % des ménages | + | RP | Ménages ne disposant d’aucune voiture : indicateur de dépendance aux transports collectifs et de risque d’isolement. |
| `log_avant1971` | Résidences principales construites avant 1971 | % | + seulement si moins de 100 DPE, sinon repère | RP | Logements antérieurs aux premières réglementations thermiques (parmi ceux dont l’époque de construction est connue) : repère pour la précarité énergétique. |
| `suroccupation` | Résidences principales suroccupées | % | + | RP | Logements où il manque au moins une pièce par rapport à la composition du ménage (norme Insee). |

## Petite enfance, enfance et jeunesse

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `accueil_jeune_enfant` | Places d’accueil du jeune enfant | pour 100 enfants de moins de 3 ans | − | CAFPE | Capacité théorique d’accueil (crèches, assistants maternels, garde à domicile, préscolarisation) pour 100 enfants de moins de 3 ans. |
| `ips_ecoles` | Indice de position sociale moyen des écoles publiques | indice | − | IPS | Moyenne simple des IPS des écoles publiques de la commune ; plus l’indice est bas, plus le milieu social des familles est défavorisé. |

## Vieillissement et autonomie

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `part_80plus` | Part des 80 ans ou plus | % | + | RP | Personnes de 80 ans ou plus dans la population. |
| `evol_80plus` | Évolution du nombre de 80 ans ou plus | % | + | RP | Variation du nombre de personnes de 80 ans ou plus entre les deux recensements. |
| `seuls_80plus` | Personnes de 80 ans ou plus vivant seules | % | + | RP | Personnes de 80 ans ou plus vivant seules, parmi celles qui vivent en logement ordinaire. |
| `seuls_65_79` | Personnes de 65 à 79 ans vivant seules | % | + | RP | Personnes de 65 à 79 ans vivant seules, parmi celles qui vivent en logement ordinaire. |
| `alloc_60plus` | Allocataires CAF de 60 ans ou plus | % des allocataires | 0 | CAF | Allocataires de 60 ans ou plus (le plus souvent bénéficiaires d’une aide au logement). |

## Santé et accès aux soins

**Comment le besoin en santé est lu.** L'APL est affiché comme repère (classe « Repère (voir zonage ARS) ») mais ne compte pas dans les écarts : la moyenne départementale est tirée par les pôles urbains, si bien que presque toutes les communes rurales apparaissent « en écart » (constaté dans un département : 110 communes sur 116). Le besoin se lit dans les zonages de l'ARS (`zonage_sante` dans les données) :
- une profession est en **manque général** quand au moins 50 % des habitants du département vivent dans sa catégorie la plus déficitaire (exemple : 88 % des habitants en zone d’intervention prioritaire) ; c'est dit dans chaque kit comme un constat départemental ;
- pour les autres professions, la commune **cumule les pénuries** quand elle est dans la catégorie la plus déficitaire pour au moins trois d'entre elles : la santé devient alors un enjeu (toujours retenu) ; une ou deux pénuries donnent un point de vigilance.
Sans zonage disponible, l'ancienne règle (écart d'APL au département) s'applique.

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `apl_mg` | Accès aux médecins généralistes (APL) | consultations par an et par habitant | − | APL | Accessibilité potentielle localisée : offre de soins accessible en tenant compte de la distance et de la demande (âge de la population). |
| `apl_inf` | Accès aux infirmiers (APL) | ETP pour 100 000 habitants | − | APL | Accessibilité potentielle localisée : offre de soins accessible en tenant compte de la distance et de la demande (âge de la population). |
| `apl_kine` | Accès aux masseurs-kinésithérapeutes (APL) | ETP pour 100 000 habitants | − | APL | Accessibilité potentielle localisée : offre de soins accessible en tenant compte de la distance et de la demande (âge de la population). |
| `apl_dent` | Accès aux chirurgiens-dentistes (APL) | ETP pour 100 000 habitants | − | APL | Accessibilité potentielle localisée : offre de soins accessible en tenant compte de la distance et de la demande (âge de la population). |
| `apl_sf` | Accès aux sages-femmes (APL) | ETP pour 100 000 femmes | − | APL | Accessibilité potentielle localisée : offre de soins accessible en tenant compte de la distance et de la demande (âge de la population). |
| `medecins_10000` | Médecins généralistes pour 10 000 habitants | pour 10 000 hab. | − | BPE | Médecins généralistes recensés dans la base permanente des équipements, rapportés à la population. |

## Accès aux droits et aux services

| Identifiant | Indicateur | Unité | Sens | Source | Définition |
|---|---|---|---|---|---|
| `france_services` | France services | structures | 0 | BPE | Nombre de France services (accompagnement aux démarches administratives). |
| `centres_sociaux` | Centres sociaux et espaces de vie sociale | structures | 0 | BPE | Équipements d’animation de la vie sociale agréés par la CAF. |

## Équipements (base permanente des équipements)

France services (A128), France Travail (agence ou point relais) (A122), Mairie (A129), Bureau de poste (A206), Relais poste (A207), Agence postale (A208), Maison de justice et du droit (A124), Point d’accès au droit (CDAD) (A126), Centre social (D506), Espace de vie sociale (D508), Médiation familiale (D507), Établissement d’accueil du jeune enfant (D502), Micro-crèche (D509), Relais petite enfance (D504), Lieu d’accueil enfants-parents (D503), Accueil de loisirs sans hébergement (D505), Protection maternelle et infantile (PMI) (D115), Protection de l’enfance : hébergement (D701), Protection de l’enfance : action éducative (D702), Personnes âgées : hébergement (D401), Personnes âgées : soins à domicile (D402), Personnes âgées : services d’aide (D403), Enfants handicapés : hébergement (D601), Enfants handicapés : services à domicile ou ambulatoires (D602), Adultes handicapés : accueil, hébergement (D603), Adultes handicapés : services d’aide (D604), Travail protégé (ESAT) (D605), Adultes handicapés : soins à domicile (D606), Centre d’hébergement et de réinsertion sociale (D703), Autre hébergement pour adultes et familles en difficulté (D710), Aide aux femmes en situation de vulnérabilité (D711), Médecin généraliste (D265), Infirmier (D281), Masseur-kinésithérapeute (D279), Chirurgien-dentiste (D277), Pharmacie (D307), Maison de santé pluridisciplinaire (D113), Centre de santé (D108), Urgences (D106), Structure psychiatrique en ambulatoire (D109), Prise en charge des addictions (D114), Gare d’intérêt national (E107), Gare d’intérêt régional (E108)

## Listes

- Écoles et collèges de la commune avec leur indice de position sociale (Éducation nationale).
- Quartiers prioritaires de la politique de la ville (2024) rattachés à la commune.
- CCAS et CIAS : existence (Sirene) et comptes sur trois ans (DGFiP) ; France services recensés dans l'annuaire Service-public (si l'annuaire répond).
- Logements privés vacants depuis plus de 2 ans (LOVAC) ; trajets domicile-travail et précarité énergétique : repères, jamais des enjeux.

## Indicateurs ajoutés par les sources complémentaires

| Identifiant | Indicateur | Unité | Sens | Source |
|---|---|---|---|---|
| `defm_abc` | Demandeurs d’emploi inscrits à France Travail (A, B, C) | pour 100 personnes de 15-64 ans | + | DARES |
| `defm_jeunes` | Part des moins de 25 ans parmi les demandeurs d’emploi | % | + | DARES |
| `defm_seniors` | Part des 50 ans ou plus parmi les demandeurs d’emploi | % | 0 | DARES |
| `evol_defm` | Évolution du nombre de demandeurs d’emploi sur 4 ans | % | + | DARES |
| `aah` | Population couverte par l’AAH (thème « handicap ») | % (arrondi) | + | CNAF |
| `aeeh` | Population couverte par l’AEEH (thème « handicap ») | % (arrondi) | + | CNAF |
| `vif` | Violences physiques intrafamiliales enregistrées | pour 1 000 habitants | + | SSMSI |
| `dpe_fg` | Logements F ou G parmi les DPE réalisés | % | + | ADEME |
| `vacance_2ans` | Logements privés vacants depuis plus de 2 ans | % du parc privé | + | LOVAC |
| `precarite_energetique` | Ménages en précarité énergétique (en cours de revue) | % des ménages | repère | Ecolab |
| `travail_commune` | Actifs travaillant dans leur commune | % des actifs occupés | repère | Insee |
| `trajet_voiture` | Actifs allant travailler en voiture | % des actifs occupés | repère | Insee |
| `ps_mg`, `ps_inf`, `ps_kine`, `ps_dent`, `ps_sf`, `ps_ortho`, `ps_psy` | Professionnels exerçant sur place | pour 10 000 habitants | 0 | RPPS |
| `hebergement_pa`, `ssiad_pa` | Places pour personnes âgées (EHPAD et résidences autonomie ; SSIAD) | pour 100 personnes de 80 ans ou plus | 0 | FINESS |
| `services_inclusion` | Services d’insertion et d’accès aux droits recensés | pour 10 000 habitants | 0 | data·inclusion |

L’indicateur BPE `medecins_10000` est remplacé par `ps_mg` quand l’Annuaire Santé est disponible.
