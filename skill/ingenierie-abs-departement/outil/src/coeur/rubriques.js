/* Chiffres d'activité que la commune peut ajouter. Uniquement des totaux par année (RG-06).
   personnes : vrai si le total compte des personnes ou des foyers (RG-07 : « moins de 5 »). lien : indicateur public à rapprocher. */
(function (A) {
  'use strict';
  const R = [
    ['aides_demandees', 'revenus', 'Demandes d’aide financière reçues', 'demandes', 1, ['taux_pauvrete', 'alloc_qf400']],
    ['aides_accordees', 'revenus', 'Aides financières accordées', 'aides', 1, null],
    ['aides_montant', 'revenus', 'Montant des aides accordées', '€', 0, null],
    ['foyers_aides', 'revenus', 'Foyers aidés au moins une fois', 'foyers', 1, ['taux_pauvrete']],
    ['aide_alimentaire', 'revenus', 'Foyers aidés pour l’alimentation', 'foyers', 1, ['alloc_qf400']],
    ['domiciliations', 'revenus', 'Personnes domiciliées au CCAS', 'personnes', 1, null],
    ['aide_energie', 'logement', 'Aides pour l’énergie (électricité, gaz, bois, fioul)', 'aides', 1, ['dpe_fg', 'log_avant1971']],
    ['aide_loyer', 'logement', 'Aides pour le loyer ou le maintien dans le logement', 'aides', 1, ['aides_logement']],
    ['demandes_hlm', 'logement', 'Demandes de logement social en attente', 'demandes', 1, ['locataires_hlm']],
    ['expulsions', 'logement', 'Procédures d’expulsion signalées', 'procédures', 1, null],
    ['logements_indignes', 'logement', 'Logements indignes ou dégradés signalés', 'logements', 1, ['vacance_2ans', 'dpe_fg']],
    ['hebergements', 'logement', 'Mises à l’abri ou hébergements temporaires', 'foyers', 1, null],
    ['rsa_suivis', 'insertion', 'Bénéficiaires du RSA accompagnés par le CCAS', 'personnes', 1, ['rsa']],
    ['aide_mobilite', 'insertion', 'Aides à la mobilité (transport, permis, carburant)', 'aides', 1, ['sans_voiture', 'trajet_voiture']],
    ['violences', 'menages', 'Situations de violences intrafamiliales accompagnées', 'situations', 1, ['vif']],
    ['parents_seuls', 'menages', 'Parents seuls reçus par le CCAS', 'personnes', 1, ['familles_mono']],
    ['creche_attente', 'enfance', 'Demandes de place en crèche sans réponse', 'demandes', 1, ['accueil_jeune_enfant']],
    ['cantine_sociale', 'enfance', 'Enfants au tarif le plus bas de la cantine', 'enfants', 1, ['ips_ecoles']],
    ['registre_fragiles', 'age', 'Personnes inscrites au registre des personnes fragiles (canicule)', 'personnes', 1, ['part_80plus']],
    ['portage_repas', 'age', 'Personnes livrées par le portage de repas', 'personnes', 1, ['part_80plus']],
    ['dossiers_apa', 'age', 'Dossiers d’allocation personnalisée d’autonomie (APA) instruits', 'dossiers', 1, ['part_80plus']],
    ['visites_aines', 'age', 'Personnes âgées visitées ou appelées régulièrement', 'personnes', 1, ['seuls_80plus']],
    ['dossiers_mdph', 'handicap', 'Dossiers de handicap accompagnés (MDPH)', 'dossiers', 1, ['aah']],
    ['sante_droits', 'sante', 'Demandes de complémentaire santé solidaire accompagnées', 'demandes', 1, ['taux_pauvrete']],
    ['passages', 'services', 'Passages ou appels à l’accueil du CCAS', 'passages', 0, null],
    ['demarches_ligne', 'services', 'Personnes aidées pour une démarche en ligne', 'personnes', 1, ['services_inclusion']],
    ['aide_legale', 'services', 'Dossiers d’aide sociale légale instruits', 'dossiers', 1, null],
  ];
  A.RUBRIQUES = R.map(([id, theme, libelle, unite, personnes, lien]) => ({ id, theme, libelle, unite, personnes: !!personnes, lien: lien || [] }));
  /** Effectif public auquel rapporter une rubrique : [indicateur, texte]. Le numérateur public est un nombre de personnes ou de foyers. */
  A.COUVERTURES = {
    rsa_suivis: ['rsa', 'foyers bénéficiaires du RSA recensés par la CAF'],
    registre_fragiles: ['part_80plus', 'habitants de 80 ans ou plus'],
    portage_repas: ['part_80plus', 'habitants de 80 ans ou plus'],
    visites_aines: ['part_80plus', 'habitants de 80 ans ou plus'],
    aide_alimentaire: ['alloc_qf400', 'foyers allocataires de la CAF à très bas revenus'],
  };
})(globalThis.ABS = globalThis.ABS || {});
