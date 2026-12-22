"""Ce qu'il reste à compléter pour que l'ABS soit conforme et complète.

Liste transparente, commune par commune : obligations légales, données non diffusées,
effectifs fragiles, données que seuls le CCAS ou ses partenaires détiennent.
"""
from . import format as F
from . import nd as ND

POURQUOI_CONCERTATION = 'Le diagnostic doit être établi avec les partenaires de l’action sociale (CASF, art. R. 123-1, II).'


def a_completer(d, appui=None):
    """Liste ordonnée de {'quoi', 'qui', 'pourquoi', 'priorite'} (priorité 1 = indispensable)."""
    t = d['territoires']
    com = t['COM']['nom']
    out = []

    def ajout(prio, quoi, qui, pourquoi):
        out.append({'priorite': prio, 'quoi': quoi, 'qui': qui, 'pourquoi': pourquoi})

    pl = next((i for i in d['indicateurs'] if i['id'] == 'pop_legale'), None)
    p = (pl or {}).get('valeurs', {}).get('COM')
    ann = d.get('annuaire') or {}
    k = d.get('ccas') or {}
    statut = k.get('statut')
    ex = ((k.get('comptes') or {}).get('exercices')) or {}
    der = max(ex) if ex else None
    if statut == 'actif':
        # Le répertoire Sirene et les comptes publics attestent que le CCAS existe : plus rien à confirmer.
        if p is not None and p < 1500:
            ajout(3, 'CCAS actif (comptes %s publiés), dans une commune de moins de 1 500 habitants : signaler toute dissolution décidée depuis.' % der,
                  'Mairie', 'Tant que le CCAS existe, il doit présenter une ABS ; sans CCAS, elle n’est pas obligatoire.')
        if ann.get('erreur') is None and not ann.get('ccas'):
            ajout(3, 'Le CCAS existe (comptes %s publiés) mais n’apparaît pas dans l’annuaire Service-public : mettre à jour la fiche.' % der, 'Mairie, CCAS', 'L’annuaire informe les habitants.')
        if ex and not any(x.get('depenses') for x in ex.values()):
            ajout(2, 'Le CCAS n’a enregistré aucune dépense de %s à %s : vérifier s’il est en sommeil et qui, de la commune ou du CCAS, porte l’action sociale.' % (min(ex), der),
                  'Mairie, CCAS', 'L’ABS doit décrire l’action sociale réellement menée, même si elle passe par le budget de la commune.')
    elif statut in ('section', 'ferme'):
        autres = ', '.join(e['nom'] for e in k.get('sections') or [])
        quoi = 'Confirmer si la commune a encore un CCAS : le sien est fermé dans le répertoire des entreprises (Sirene)'
        if statut == 'section':
            quoi += ' ; il reste seulement « %s »' % autres
        if der:
            quoi += ' ; derniers comptes publiés : %s (%s)' % (der, 'au nom de ce dernier' if k.get('comptes_de') in [e['nom'] for e in k.get('sections') or []] else 'CCAS de la commune')
        ajout(1, quoi + '.', 'Mairie', 'Sans CCAS ni CIAS, l’ABS n’est pas obligatoire ; avec l’un des deux, elle l’est.' if p is not None and p < 1500 else 'Un CCAS est obligatoire à partir de 1 500 habitants.')
    else:
        if p is not None and p < 1500:
            ajout(1, 'Confirmer que la commune a conservé son CCAS (population totale légale : %s habitants, sous le seuil de 1 500).' % F.nombre(p),
                  'Mairie', 'Sans CCAS, l’ABS n’est pas obligatoire ; avec un CCAS, elle l’est.')
        if ann.get('erreur') is None and not ann.get('ccas'):
            ajout(1, 'Le CCAS %s n’apparaît pas dans l’annuaire Service-public : confirmer son existence et mettre à jour la fiche de l’annuaire.' % F.de_(com),
                  'Mairie, CCAS', 'Un CCAS est obligatoire à partir de 1 500 habitants ; l’annuaire informe les habitants.')
    if p is not None and 1500 <= p < 1650:
        ajout(2, 'Population proche du seuil (%s habitants) : vérifier la population totale légale en vigueur au moment de la présentation.' % F.nombre(p),
              'Mairie', 'Le seuil de 1 500 habitants rend le CCAS obligatoire.')
    for x in k.get('cias') or []:
        ajout(2, 'Un centre intercommunal d’action sociale existe dans l’intercommunalité (créé en %s) : se coordonner avec lui, car il doit aussi produire une ABS.' % (x.get('creation') or '')[:4],
              'CCAS, CIAS', 'Partager le diagnostic et les données évite deux analyses parallèles.')
    ajout(1, 'Organiser la concertation : entretiens ou réunion avec les partenaires (tout est prêt dans le « cahier de concertation »).',
          'CCAS, avec les partenaires', POURQUOI_CONCERTATION)
    ajout(1, 'Ajouter les données d’activité du CCAS, agrégées sur trois ans : demandes et aides facultatives par motif, domiciliations, aide alimentaire, dossiers instruits%s.'
          % (' (tableau à la fin de cette fiche, montants déjà remplis)' if any(x.get('depenses') for x in ex.values()) else ' (tableau à la fin de cette fiche)'),
          'CCAS', ('Les comptes publics donnent les montants, pas les besoins : ' if ex else '') + 'seul le CCAS connaît le nombre et le motif des demandes.')
    ajout(1, 'Relire les enjeux proposés, les compléter par les observations de terrain et choisir les priorités.',
          'Élus et direction du CCAS', 'Le premier jet est automatique : il repère des écarts, il ne les interprète pas.')
    ajout(1, 'Présenter le rapport au conseil d’administration et délibérer (projet de délibération en annexe du rapport).',
          'Conseil d’administration du CCAS', 'Échéance légale : 31 décembre 2027 (CASF, art. R. 123-1, III).')
    manque = ND.manquants(d, [i for i in d['indicateurs'] if i['valeurs'].get('DEP') is not None], ('COM',))
    if manque:
        par = {}
        for i, _, r in manque:
            par.setdefault(r, []).append(i['libelle'])
        rempl = [i['libelle'][0].lower() + i['libelle'][1:] for i, _, _ in manque if i['valeurs'].get('EPCI') is not None]
        ajout(2, 'Chiffres non disponibles pour la commune. ' + ' '.join('%s : %s.' % (', '.join(l), r) for r, l in par.items()),
              'CCAS',
              ('Citer à la place la valeur de l’intercommunalité, en le disant (%s). ' % ', '.join(rempl) if rempl else '') + 'Pour le reste, s’appuyer sur ce que le CCAS et ses partenaires observent.')
    if (d.get('precarite_annees') or {}):
        ajout(3, 'Précarité énergétique : confronter l’indicateur public, en cours de revue, aux demandes d’aide pour l’énergie reçues par le CCAS.', 'CCAS',
              'Les valeurs communales changent fortement d’une année à l’autre : elles ne suffisent pas à conclure.')
    faibles = [i['libelle'] for i in d['indicateurs'] if i.get('effectif_faible') and i.get('sens')]
    if faibles:
        ajout(3, 'Indicateurs calculés sur de petits effectifs, à lire avec prudence : %s.' % ', '.join(faibles),
              'Rédacteur du rapport', 'En dessous de 20 personnes (50 pour une évolution), la comparaison n’est pas significative.')
    if d.get('qpv'):
        ajout(2, 'Ajouter les données du contrat de ville pour les quartiers prioritaires (%s).' % ', '.join(q['nom'] for q in d['qpv']),
              'Commune, intercommunalité (contrat de ville)', 'Les moyennes communales masquent les écarts entre quartiers.')
    if d.get('erreurs'):
        ajout(2, 'Relancer la collecte : sources indisponibles le %s (%s).' % (d['date_collecte'][:10], ', '.join(sorted(d['erreurs']))),
              'Rédacteur du rapport', 'Les indicateurs de ces sources manquent dans les documents.')
    for x in (appui or {}).get('a_faire', []):
        ajout(x.get('priorite', 1), x['quoi'], x.get('qui', ''), x.get('pourquoi', ''))
    for x in (appui or {}).get('donnees_a_fournir', []):
        ajout(2, x['quoi'], x.get('qui', ''), x.get('pourquoi', 'Données agrégées non publiques, utiles au diagnostic.'))
    ajout(3, 'Actualiser les chiffres à l’été 2027, à la publication du recensement suivant.',
          'Rédacteur du rapport', 'Les données les plus récentes au moment de la présentation au conseil d’administration.')
    z = (d.get('zonage_sante') or {}).get('professions') or []
    if not z:
        ajout(2, 'Ajouter le classement de la commune dans les zonages de l’ARS (médecins, infirmiers, kinésithérapeutes, sages-femmes, dentistes, orthophonistes).',
              'CCAS', 'C’est la référence réglementaire pour lire l’accès aux soins ; la collecte n’a pas pu la lire.')
    else:
        an = int((d.get('date_collecte') or '2026')[:4])
        vieux = [p for p in z if (p.get('date_arrete') or '')[-4:].isdigit() and int(p['date_arrete'][-4:]) <= an - 3]
        if vieux:
            ajout(2, 'Vérifier sur le site de l’ARS l’arrêté de zonage en vigueur pour les %s : le fichier national indique un arrêté de %s.'
                  % (', '.join(p['profession'][0].lower() + p['profession'][1:] for p in vieux), ', '.join(sorted({p['date_arrete'][-4:] for p in vieux}))),
                  'CCAS', 'Un arrêté plus récent peut changer le classement de la commune et donc l’enjeu « accès aux soins ».')
    out.sort(key=lambda x: x['priorite'])
    return out


def resume_court(items):
    """Texte court pour un tableau de pilotage."""
    return ' | '.join(('[%d] ' % x['priorite']) + x['quoi'].split(' : ')[0][:110] for x in items if x['priorite'] <= 2)
