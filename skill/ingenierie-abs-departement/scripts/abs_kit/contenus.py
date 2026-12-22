"""Contenus types par thème : propositions à débattre pendant la concertation et pistes d'action à discuter.

Ce sont des propositions à soumettre aux partenaires et au conseil d'administration,
jamais des conclusions. Une organisation peut adapter ce fichier à ses dispositifs.
"""

QUESTIONS = {
    'demo': ['Repérer les quartiers ou hameaux qui gagnent ou perdent des habitants, et comprendre pourquoi.',
             'Identifier les nouveaux publics qui arrivent (jeunes ménages, retraités, familles en difficulté).'],
    'menages': ['Faire le point sur le nombre de familles monoparentales accompagnées par le CCAS et ses partenaires, et sur leurs besoins (garde, logement, budget).',
                'Vérifier que les personnes vivant seules sont repérées en cas de difficulté (canicule, isolement, perte d’autonomie).',
                'Voir avec les partenaires comment les victimes de violences intrafamiliales sont repérées, mises à l’abri et accompagnées (gendarmerie, associations, logement d’urgence).'],
    'revenus': ['Regarder quelles demandes d’aide facultative ont augmenté depuis trois ans (alimentaire, énergie, loyers).',
                'Repérer les droits que les habitants demandent le moins (prime d’activité, complémentaire santé solidaire, aides au logement).'],
    'insertion': ['Recenser les freins à l’emploi qui reviennent le plus (mobilité, garde d’enfants, santé, maîtrise du français, numérique).',
                  'Voir comment les jeunes sans emploi ni formation sont repérés et orientés (mission locale, France Travail).'],
    'logement': ['Repérer les logements qui posent problème (indignes, énergivores, inadaptés au vieillissement ou au handicap).',
                 'Vérifier que les ménages sans voiture accèdent aux services, à l’emploi et aux soins.'],
    'enfance': ['Demander aux familles si elles trouvent une solution de garde, notamment en horaires atypiques.',
                'Recueillir les besoins de soutien à la parentalité auprès des écoles, de la PMI et des associations.'],
    'age': ['Faire le point sur le nombre de personnes âgées isolées connues du CCAS (registre canicule, portage de repas, visites).',
            'Vérifier que l’offre d’aide à domicile répond aux demandes, et dans quels délais.'],
    'handicap': ['Faire le point sur le nombre de personnes en situation de handicap connues du CCAS et de ses partenaires, et sur leurs demandes (logement adapté, transport, aide à domicile, droits).',
                 'Voir si les familles d’enfants handicapés trouvent un mode de garde, une scolarisation et des loisirs adaptés.'],
    'sante': ['Regarder si les habitants trouvent un médecin traitant, et quels renoncements aux soins sont observés.',
              'Recueillir auprès des partenaires les besoins en santé mentale et en addictions.'],
    'services': ['Vérifier que les habitants savent où s’adresser pour leurs démarches (mairie, CCAS, France services).',
                 'Repérer les démarches qui posent le plus de difficultés numériques.'],
}

PISTES = {
    'demo': 'Suivre chaque année l’évolution de la population et de sa structure par âge, et partager ce tableau de bord avec les élus.',
    'menages': 'Renforcer le repérage et l’accompagnement des familles monoparentales et des personnes isolées, avec la CAF et l’Agence départementale des solidarités.',
    'revenus': 'Lancer une démarche contre le non-recours aux droits (rendez-vous des droits, permanences, campagnes ciblées) avec la CAF, la CPAM et les associations.',
    'insertion': 'Coordonner avec France Travail, la mission locale et le Département l’accompagnement vers l’emploi des publics les plus éloignés, en levant les freins de mobilité et de garde.',
    'logement': 'Organiser le repérage des situations de logement dégradé ou de précarité énergétique et l’orientation vers les aides existantes (Anah, fonds de solidarité logement).',
    'enfance': 'Étudier avec la CAF et la PMI l’offre d’accueil du jeune enfant et le soutien à la parentalité au regard des besoins des familles.',
    'age': 'Structurer la prévention de l’isolement des personnes âgées (registre, visites, lien avec l’aide à domicile) et anticiper l’adaptation des logements.',
    'handicap': 'Avec la Maison de l’autonomie et les établissements et services, repérer les besoins des personnes handicapées et de leurs aidants (logement, mobilité, accès aux droits, répit) et rendre les services communaux accessibles.',
    'sante': 'Travailler avec le contrat local de santé, la CPTS et l’ARS sur l’accès aux soins de proximité et l’accompagnement des personnes qui renoncent aux soins.',
    'services': 'Rendre lisible le parcours des habitants entre mairie, CCAS, France services et partenaires, et proposer un accompagnement au numérique.',
}

PARTENAIRES = [
    'Agence départementale des solidarités (Département) : accompagnement social, protection de l’enfance, insertion (RSA)',
    'Maison de l’autonomie (Département) : personnes âgées, personnes handicapées (APA, PCH)',
    'Protection maternelle et infantile (Département)',
    'CAF : allocataires, petite enfance, parentalité, animation de la vie sociale',
    'MSA : ressortissants agricoles',
    'CPAM et complémentaire santé solidaire',
    'France Travail et mission locale',
    'Bailleurs sociaux',
    'Services d’aide et de soins à domicile, établissements pour personnes âgées ou handicapées',
    'Professionnels de santé, maison de santé, contrat local de santé, CPTS',
    'Écoles, collèges, services enfance-jeunesse',
    'Associations caritatives, d’insertion, centres sociaux',
    'France services',
]
