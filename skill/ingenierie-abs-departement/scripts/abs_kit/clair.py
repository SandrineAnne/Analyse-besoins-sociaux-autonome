"""Phrases en langage courant : « Sur 100 ménages, 33 sont composés d'une seule personne… »

Chaque phrase est calculée à partir des données ; aucune n'interprète. Les indicateurs calculés sur de
trop petits effectifs ne sont jamais mis en avant.
"""
from . import format as F, marque

SUR_100 = {  # id -> (sur 100 quoi, verbe et complément)
    'part_y_lt20': ('habitants', 'ont moins de 20 ans'), 'part_y_ge65': ('habitants', 'ont 65 ans ou plus'),
    'part_80plus': ('habitants', 'ont 80 ans ou plus'), 'seuls_80plus': ('personnes de 80 ans ou plus', 'vivent seules'),
    'seuls_65_79': ('personnes de 65 à 79 ans', 'vivent seules'),
    'menages_seuls': ('ménages', 'sont composés d’une seule personne'), 'familles_mono': ('familles avec enfants', 'n’ont qu’un parent au foyer'),
    'familles_nomb': ('familles avec enfants', 'ont trois enfants ou plus'),
    'taux_pauvrete': ('habitants', 'vivent sous le seuil de pauvreté'), 'alloc_qf400': ('allocataires de la CAF', 'ont de très bas revenus'),
    'chomage': ('actifs de 15 à 64 ans', 'se déclarent au chômage'), 'sans_diplome': ('habitants sortis de l’école', 'n’ont pas de diplôme'),
    'chomage_jeunes': ('jeunes actifs de 15 à 24 ans', 'se déclarent au chômage'),
    'rsa': ('ménages', 'perçoivent le RSA'), 'ppa': ('ménages', 'perçoivent la prime d’activité'), 'aides_logement': ('ménages', 'reçoivent une aide au logement'),
    'defm_abc': ('personnes de 15 à 64 ans', 'sont inscrites à France Travail'),
    'trajet_voiture': ('actifs ayant un emploi', 'vont travailler en voiture'), 'travail_commune': ('actifs ayant un emploi', 'travaillent dans leur commune'),
    'vacance_2ans': ('logements privés', 'sont vides depuis plus de deux ans'), 'sans_voiture': ('ménages', 'n’ont pas de voiture'),
    'dpe_fg': ('logements diagnostiqués', 'sont très énergivores (classes F ou G)'), 'proprietaires': ('ménages', 'sont propriétaires de leur logement'),
    'log_avant1971': ('logements', 'datent d’avant 1971'), 'suroccupation': ('logements', 'sont trop petits pour le ménage qui y vit'),
    'locataires_hlm': ('ménages', 'sont locataires d’un logement social'), 'locataires_prive': ('ménages', 'sont locataires dans le privé'),
    'aah': ('habitants', 'sont couverts par l’allocation aux adultes handicapés'),
    'aeeh': ('habitants', 'sont couverts par l’allocation d’éducation de l’enfant handicapé'),
    'alloc_mono': ('allocataires de la CAF', 'élèvent seuls leurs enfants'),
}
COURT = {  # libellé court des tuiles et des cartes
    'pop': 'habitants', 'evol_pop': 'd’habitants par an', 'part_y_ge65': 'ont 65 ans ou plus', 'part_y_lt20': 'ont moins de 20 ans',
    'menages_seuls': 'des ménages : une personne seule', 'familles_mono': 'des familles : un seul parent', 'familles_nomb': 'des familles : 3 enfants ou plus',
    'vif': 'violences intrafamiliales pour 1 000 habitants',
    'taux_pauvrete': 'vivent sous le seuil de pauvreté', 'niveau_vie_median': 'niveau de vie médian par an', 'alloc_qf400': 'des allocataires CAF à très bas revenus',
    'allocataires': 'foyers allocataires de la CAF', 'couverture_caf': 'des habitants couverts par la CAF',
    'chomage': 'des actifs se déclarent au chômage', 'sans_diplome': 'n’ont pas de diplôme', 'rsa': 'ménages au RSA sur 100', 'ppa': 'ménages avec prime d’activité sur 100',
    'defm_abc': 'inscrits à France Travail pour 100 personnes de 15-64 ans', 'trajet_voiture': 'vont travailler en voiture', 'activite': 'des 15-64 ans sont actifs',
    'vacance_2ans': 'des logements privés vides depuis plus de 2 ans', 'sans_voiture': 'des ménages sans voiture', 'dpe_fg': 'des diagnostics classés F ou G',
    'proprietaires': 'des ménages propriétaires', 'log_avant1971': 'des logements d’avant 1971', 'suroccupation': 'des logements suroccupés', 'aides_logement': 'ménages aidés pour le logement sur 100',
    'locataires_hlm': 'des ménages en logement social',
    'accueil_jeune_enfant': 'places d’accueil pour 100 enfants de moins de 3 ans', 'ips_ecoles': 'indice social moyen des écoles publiques',
    'part_80plus': 'ont 80 ans ou plus', 'seuls_80plus': 'des 80 ans ou plus vivent seuls', 'evol_80plus': 'de personnes de 80 ans ou plus depuis 2017',
    'seuls_65_79': 'des 65-79 ans vivent seuls',
    'aah': 'couverts par l’allocation adulte handicapé', 'aeeh': 'couverts par l’allocation enfant handicapé',
    'apl_mg': 'consultations de généraliste par an et par habitant', 'apl_inf': 'infirmiers accessibles pour 100 000 habitants', 'apl_kine': 'kinésithérapeutes accessibles pour 100 000 habitants',
    'services_inclusion': 'services d’insertion pour 10 000 habitants', 'france_services': 'France services dans la commune', 'centres_sociaux': 'centre social ou espace de vie sociale',
}
CLES = {  # indicateurs parlants par thème, dans l'ordre de préférence
    'demo': ['pop', 'evol_pop', 'part_y_ge65'], 'menages': ['menages_seuls', 'familles_mono', 'vif', 'familles_nomb'],
    'revenus': ['taux_pauvrete', 'niveau_vie_median', 'alloc_qf400', 'couverture_caf', 'allocataires'],
    'insertion': ['chomage', 'defm_abc', 'sans_diplome', 'rsa', 'trajet_voiture', 'activite'],
    'logement': ['vacance_2ans', 'sans_voiture', 'dpe_fg', 'proprietaires', 'log_avant1971'],
    'enfance': ['part_y_lt20', 'accueil_jeune_enfant', 'ips_ecoles', 'aeeh'], 'age': ['part_80plus', 'seuls_80plus', 'evol_80plus', 'seuls_65_79'],
    'handicap': ['aah', 'aeeh'], 'sante': ['apl_mg', 'apl_inf', 'apl_kine'], 'services': ['france_services', 'centres_sociaux', 'services_inclusion'],
}


def valeur(x, v):
    """Valeur courte pour les tuiles : une décimale au plus."""
    return F.nombre(v, 1) if x['id'].startswith('apl_mg') and v is not None else F.valeur(x, v, court=True)


def ind(d, i):
    return next((x for x in d['indicateurs'] if x['id'] == i), None)


def solide(i):
    return i is not None and i['valeurs'].get('COM') is not None and not i.get('effectif_faible')


def cles(d, theme, n=3):
    """Trois indicateurs au plus : d'abord ceux qui s'écartent le plus, puis les plus parlants."""
    th = next((t for t in d['analyse']['themes'] if t['code'] == theme), None) or {'signaux': []}
    out = []
    if theme == 'demo':
        ordre = CLES['demo']
    else:
        ordre = [s for s in th['signaux'] if s in COURT][:2] + CLES.get(theme, [])
    for i in ordre:
        x = ind(d, i)
        if solide(x) and x not in out:
            out.append(x)
    return out[:n]


def _dep(d):
    n = d['territoires']['DEP']['nom'] or 'département'
    return n


NOMS_DEP = marque.NOMS_DEP  # {'86': 'la Vienne'} : nom du département dans les phrases, sinon « le département »


def le_dep(d):
    return NOMS_DEP.get(d['territoires']['DEP']['code'], 'le département')


def _tout(dep):
    return ('toute ' if dep.startswith('la ') else 'toutes ' if dep.startswith('les ') else 'tout ') + dep


def comparaison(d, x, plus='plus', moins='moins'):
    v, r = x['valeurs'].get('COM'), x['valeurs'].get('DEP')
    if r is None or v is None:
        return ''
    if x['id'] in SUR_100:
        base = _base(x)
        rr = F.nombre(r * base / 100.0)
        a, b = round(v * base / 100.0), round(r * base / 100.0)
    else:
        rr = F.nombre(r, 1) if x['id'] in ('apl_mg', 'vif') else F.nombre(r) if x['id'] == 'accueil_jeune_enfant' else F.valeur(x, r, court=True)
        a, b = v, r
    proche = abs(v - r) <= 0.1 * abs(r) if r else v == r
    if a == b or proche:
        return 'C’est comparable à la moyenne dans %s (%s).' % (le_dep(d), rr)
    return 'C’est %s que dans %s (%s).' % (plus if v > r else moins, le_dep(d), rr)


def _base(x):
    v = x['valeurs']['COM']
    return 1000 if 0 < v < 3 and x.get('note') != 'arrondi' else 100


def phrase(d, x):
    """Une à deux phrases simples pour un indicateur, ou None si aucun modèle n'existe."""
    if x is None or x['valeurs'].get('COM') is None:
        return None
    i, v = x['id'], x['valeurs']['COM']
    com = d['territoires']['COM']['nom']
    if i in SUR_100:
        b = _base(x)
        n = round(v * b / 100.0)
        quoi, verbe = SUR_100[i]
        if n == 1:
            verbe = {'sont': 'est', 'ont': 'a', 'vivent': 'vit', 'perçoivent': 'perçoit', 'reçoivent': 'reçoit', 'vont': 'va', 'travaillent': 'travaille', 'datent': 'date',
                     'élèvent': 'élève', 'se': 'se', 'n’ont': 'n’a'}.get(verbe.split(' ')[0], verbe.split(' ')[0]) + ' ' + ' '.join(verbe.split(' ')[1:])
            for p, s in (('déclarent', 'déclare'), ('couverts', 'couvert'), ('composés', 'composé'), ('inscrites', 'inscrite'), ('propriétaires', 'propriétaire'), ('locataires', 'locataire'), ('vides', 'vide'),
                         ('énergivores', 'énergivore'), ('petits', 'petit'), ('leurs enfants', 'ses enfants'), ('leur commune', 'sa commune'), ('seules', 'seule')):
                verbe = verbe.replace(p, s)
        if not n:
            return 'Moins d’un cas sur %s %s : %s. %s' % (F.nombre(b), quoi, COURT.get(i, x['libelle']), comparaison(d, x))
        return 'Sur %s %s, %s %s. %s' % (F.nombre(b), quoi, F.nombre(n), verbe, comparaison(d, x))
    if i == 'evol_pop':
        t = 'La population augmente' if v > 0.1 else 'La population baisse' if v < -0.1 else 'La population est stable'
        r = x['valeurs'].get('DEP')
        return '%s : %s par an depuis %s%s.' % (t, F.valeur(x, v, court=True), x['millesime'][:4], (' (%s : %s)' % (_dep(d), F.valeur(x, r, court=True))) if r is not None else '')
    if i == 'niveau_vie_median':
        return 'La moitié des habitants vit avec moins de %s\xa0€ par mois (équivalent pour une personne seule). %s' % (
            F.nombre(v / 12), comparaison_mensuelle(d, x))
    if i == 'accueil_jeune_enfant':
        return 'Pour 100 enfants de moins de 3 ans, il existe %s places d’accueil, tous modes de garde confondus. %s' % (F.nombre(v), comparaison(d, x))
    if i == 'ips_ecoles':
        return 'L’indice social moyen des écoles publiques est de %s (%s : %s). Plus il est bas, plus les familles sont en difficulté.' % (F.nombre(v), _dep(d), F.nombre(x['valeurs'].get('DEP')))
    if i == 'apl_mg':
        return 'Chaque habitant peut accéder à %s consultations de médecin généraliste par an. %s' % (F.nombre(v, 1), comparaison(d, x))
    if i == 'evol_80plus':
        if abs(v) < 0.5:
            return 'Le nombre d’habitants de 80 ans ou plus est stable depuis six ans (%s : %s).' % (_dep(d), F.valeur(x, x['valeurs'].get('DEP'), court=True))
        return 'Le nombre d’habitants de 80 ans ou plus %s de %s en six ans (%s : %s).' % ('a augmenté' if v > 0 else 'a baissé', F.nombre(abs(v)) + '\xa0%', _dep(d), F.valeur(x, x['valeurs'].get('DEP'), court=True))
    if i == 'vif':
        return 'La police et la gendarmerie ont enregistré %s victimes de violences physiques intrafamiliales pour 1 000 habitants. %s' % (F.nombre(v, 1), comparaison(d, x))
    if i == 'pop':
        return '%s compte %s habitants (recensement %s).' % (com, F.nombre(v), x['millesime'])
    return None


def comparaison_mensuelle(d, x):
    v, r = x['valeurs']['COM'], x['valeurs'].get('DEP')
    if r is None:
        return ''
    if abs(v - r) <= 0.05 * r:
        return 'C’est comparable à la moyenne dans %s (%s\xa0€).' % (le_dep(d), F.nombre(r / 12))
    return 'C’est %s que dans %s (%s\xa0€).' % ('plus' if v > r else 'moins', le_dep(d), F.nombre(r / 12))


def phrases(d, theme, n=3):
    out = []
    for x in cles(d, theme, 6):
        p = phrase(d, x)
        if p:
            out.append(p.strip())
    if theme == 'services':
        out = _phrases_services(d) + out
    if theme == 'handicap':
        out += _phrases_offre(d, 'handicap')
    if theme in PROCHE:
        o = _phrase_offre_proche(d, theme)
        if o:
            out = out[:n] + [o]
            n += 1
    if not out:
        out = ['Trop peu de personnes sont concernées pour décrire ce thème sans risque d’erreur : la connaissance du terrain est ici la meilleure source.']
    return out[:n]


PROCHE = {  # équipements cités dans les pages de lecture : code -> nom courant
    'enfance': [('D502', 'crèche ou halte-garderie'), ('D509', 'micro-crèche'), ('D504', 'relais petite enfance'), ('D503', 'lieu d’accueil enfants-parents'), ('D505', 'accueil de loisirs'), ('D115', 'PMI')],
    'age': [('D401', 'hébergement pour personnes âgées'), ('D402', 'soins à domicile'), ('D403', 'aide à domicile')],
    'insertion': [('A122', 'France Travail'), ('D703', 'hébergement et réinsertion')]}


def _phrase_offre_proche(d, theme):
    eq = d.get('equipements') or {}
    com = d['territoires']['COM']['nom']
    ici = [nom for k, nom in PROCHE[theme] if (eq.get(k) or {'valeurs': {}})['valeurs'].get('COM')]
    ail = [nom for k, nom in PROCHE[theme] if not (eq.get(k) or {'valeurs': {}})['valeurs'].get('COM') and (eq.get(k) or {'valeurs': {}})['valeurs'].get('EPCI')]
    if not ici and not ail:
        return None
    p = 'Sur place : %s.' % ', '.join(ici) if ici else 'Aucun équipement de ce type %s.' % F.a_(com)
    return p + (' Ailleurs dans l’intercommunalité : %s.' % ', '.join(ail) if ail else '')


def _phrases_offre(d, theme):
    ici = len([e for e in d.get('finess_commune') or [] if e['theme'] == theme])
    ail = (d.get('finess_epci') or {}).get(theme) or 0
    com = d['territoires']['COM']['nom']
    if not ici and not ail:
        return ['Aucun établissement ou service spécialisé n’est recensé dans l’intercommunalité.']
    s = 's' if ici > 1 else ''
    debut = '%s établissement%s ou service%s spécialisé%s %s implanté%s %s' % (F.nombre(ici) if ici else 'Aucun', s, s, s, 'sont' if ici > 1 else 'est' if ici else 'n’est', s, F.a_(com))
    return [debut + (' ; l’intercommunalité en compte %s autre%s.' % (F.nombre(ail), 's' if ail > 1 else '') if ici and ail else ' ; l’intercommunalité en compte %s.' % F.nombre(ail) if ail else '.')]


def _phrases_services(d):
    eq = d.get('equipements') or {}
    com = d['territoires']['COM']['nom']
    out = []
    fs = eq.get('A128')
    if fs:
        a, b = fs['valeurs'].get('COM') or 0, fs['valeurs'].get('EPCI') or 0
        out.append(('Un espace France services est ouvert %s.' % F.a_(com) if a == 1 else '%s espaces France services sont ouverts %s.' % (F.nombre(a), F.a_(com))) if a else
                   'Il n’y a pas de France services %s ; %s.' % (F.a_(com), ('le plus proche est dans l’intercommunalité' if b == 1 else 'l’intercommunalité en compte %s' % F.nombre(b)) if b else 'l’intercommunalité n’en compte pas non plus'))
    cs = sum((eq.get(k) or {'valeurs': {}})['valeurs'].get('COM') or 0 for k in ('D506', 'D508'))
    csi = sum((eq.get(k) or {'valeurs': {}})['valeurs'].get('EPCI') or 0 for k in ('D506', 'D508'))
    out.append('%s compte %s.' % (com, '%s centres sociaux ou espaces de vie sociale' % F.nombre(cs) if cs > 1 else 'un centre social ou espace de vie sociale') if cs else
               'Ni centre social ni espace de vie sociale %s ; %s.' % (F.a_(com), 'l’intercommunalité en compte %s' % F.nombre(csi) if csi else 'l’intercommunalité n’en compte pas non plus'))
    n = len(d.get('inclusion_commune') or [])
    out.append('%s service%s d’insertion ou d’accès aux droits %s recensé%s sur place.' % ((F.nombre(n), 's' if n > 1 else '', 'sont' if n > 1 else 'est', 's' if n > 1 else '') if n else ('Aucun', '', 'n’est', '')))
    return out


STATUTS = {  # clé -> (libellé, couleur du repère, forme)
    'fort': ('Écart à examiner', '7A1F5C', '▲'), 'surveiller': ('Point à surveiller', '8A5A00', '◆'),
    'peu': ('Trop peu de cas pour conclure', '7F8AA0', '○'), 'proche': ('Proche du département', '7F8AA0', '●'), 'favorable': ('Plutôt favorable', '1F6F5C', '✓')}


def statut(d, theme):
    t = next((x for x in d['analyse']['themes'] if x['code'] == theme), None)
    if not t:
        return 'proche'
    if theme in d['analyse']['enjeux'] or t['score'] >= 2:
        return 'fort'
    if t['score'] == 1:
        return 'surveiller'
    if theme not in ('sante', 'services', 'demo', 'handicap') and len([x for x in d['indicateurs'] if x['theme'] == theme and x.get('classe')]) < 1:
        return 'peu'
    return 'favorable' if t['atouts'] >= 2 else 'proche'


TITRES = {
    'revenus': 'La pauvreté et les bas revenus pèsent plus qu’ailleurs', 'insertion': 'L’accès à l’emploi ou à la formation est plus difficile',
    'menages': 'Des familles et des personnes seules à accompagner', 'logement': 'Le logement ou la mobilité pèsent sur les ménages',
    'enfance': 'Des familles avec moins de ressources ou de solutions', 'age': 'Des aînés plus nombreux ou plus seuls',
    'sante': 'Se soigner près de chez soi est plus difficile', 'handicap': 'Le handicap concerne davantage de foyers',
    'services': 'Des droits et des services moins faciles d’accès', 'demo': 'Une population qui évolue moins bien que dans le département'}


def titre(d, theme):
    s = statut(d, theme)
    dep = le_dep(d)
    if s == 'fort':
        return TITRES[theme]
    if s == 'surveiller':
        t = next(x for x in d['analyse']['themes'] if x['code'] == theme)
        x = ind(d, t['signaux'][0]) if t['signaux'] else None
        if theme == 'sante' and (d['analyse'].get('zonage') or {}).get('generales'):
            return 'Des soins difficiles à trouver, comme dans %s' % _tout(dep)
        return 'Un point à surveiller : %s' % (x['libelle'][0].lower() + x['libelle'][1:].split(' (')[0]) if x else 'Un point à surveiller'
    if s == 'peu':
        return 'Trop peu de cas pour conclure : à nourrir par le terrain'
    if theme == 'sante' and (d['analyse'].get('zonage') or {}).get('generales'):
        return 'Des soins difficiles à trouver, comme dans %s' % _tout(dep)
    if theme == 'services':
        return 'Où s’adresser pour ses droits et ses démarches'
    if theme == 'handicap':
        return 'Une situation proche du département' if dep == 'le département' else 'Une situation proche de la moyenne dans %s' % dep
    return ('Une situation plutôt plus favorable que dans %s' if s == 'favorable' else 'Une situation proche de la moyenne dans %s') % dep


NOMS = {'demo': 'Population', 'menages': 'Familles et ménages', 'revenus': 'Revenus', 'insertion': 'Emploi et formation', 'logement': 'Logement et mobilité',
        'enfance': 'Enfance et jeunesse', 'age': 'Aînés', 'handicap': 'Handicap', 'sante': 'Santé', 'services': 'Droits et services'}
