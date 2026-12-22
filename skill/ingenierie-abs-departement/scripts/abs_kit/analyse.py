"""Comparaisons, repérage des écarts, enjeux et premier jet de rédaction.

Règle : un écart est un signal à examiner avec les partenaires, jamais une conclusion.
Le premier jet produit ici est volontairement factuel ; la skill demande à l'assistant de le
relire, de le reformuler et d'y ajouter ce que la commune sait du terrain.
"""
from . import format as F
from . import nd
from . import clair
from .contenus import QUESTIONS, PISTES, PARTENAIRES

SEUILS = {'relatif': (10.0, 25.0), 'points': (5.0, 15.0)}
EFFECTIF_MIN = 20  # en dessous, on montre la valeur sans la comparer
# Indicateurs dont une valeur favorable constitue une ressource pour le territoire (« points d'appui »).
ATOUTS = {'apl_mg', 'apl_inf', 'apl_kine', 'apl_dent', 'apl_sf', 'medecins_10000', 'accueil_jeune_enfant', 'activite', 'chomage',
          'chomage_jeunes', 'taux_pauvrete', 'niveau_vie_median', 'alloc_qf400', 'sans_diplome', 'ips_ecoles', 'suroccupation', 'vacance', 'vacance_2ans'}


def ecart(ind, ref):
    """Écart orienté dans le sens du besoin (positif = plus de besoin que la référence)."""
    v = ind['valeurs'].get('COM')
    r = ind['valeurs'].get(ref)
    if v is None or r is None or ind['sens'] == 0:
        return None
    if ind['type'] == 'evolution' or ind.get('note') == 'arrondi':
        return (v - r) * ind['sens']
    if r == 0:
        return None
    return (v - r) / abs(r) * 100.0 * ind['sens']


def classe(ind, e):
    if e is None:
        return None
    a, b = (2.0, 3.0) if ind.get('note') == 'arrondi' else SEUILS['points' if ind['type'] == 'evolution' else 'relatif']
    if e >= b:
        return 'fort'
    if e >= a:
        return 'modere'
    if e <= -b:
        return 'tres_favorable'
    if e <= -a:
        return 'favorable'
    return 'proche'


LIBELLE_CLASSE = {'fort': 'Écart marqué', 'modere': 'Écart modéré', 'proche': 'Proche du département',
                  'favorable': 'Plus favorable', 'tres_favorable': 'Nettement plus favorable', None: 'Non comparé',
                  'repere': 'Repère (voir zonage ARS)'}


def _court(prof):
    return prof[0].lower() + prof[1:]


def zonage_resume(d):
    """Lecture du zonage ARS : professions en pénurie générale dans le département, et pénuries propres à la commune."""
    z = d.get('zonage_sante') or {}
    prof = z.get('professions') or []
    if not prof:
        return None
    generales = [p for p in prof if p['generale_dep']]
    autres = [p for p in prof if not p['generale_dep']]
    propres = [p for p in autres if p['penurie_max']]
    return {'generales': generales, 'autres': autres, 'propres': propres, 'n': len(propres),
            'score': max(0, len(propres) - 1)}


def analyser(d):
    ref = 'DEP'
    nd.nettoyer(d)
    for ind in d['indicateurs']:
        num = (ind.get('numerateur') or {}).get('COM')
        den = (ind.get('denominateur') or {}).get('COM')
        faible = num is not None and num < EFFECTIF_MIN and ind['type'] not in ('nombre', 'niveau', 'indice')
        if ind.get('den_min') and den is not None and den < ind['den_min']:
            faible = True
        if ind['type'] == 'evolution' and ((num is not None and num < 50) or (den is not None and den < 50)):
            faible = True  # une évolution sur de petits effectifs n'a pas de sens
        ind['effectif_faible'] = bool(faible)
        e_dep, e_fr = ecart(ind, 'DEP'), ecart(ind, 'FR')
        ind['ecart_dep'] = None if e_dep is None else round(e_dep, 1)
        ind['ecart_fr'] = None if e_fr is None else round(e_fr, 1)
        ind['classe'] = None if faible else classe(ind, e_dep)
        ind['classe_fr'] = None if faible else classe(ind, e_fr)
    zr = zonage_resume(d)
    if zr:
        # L'APL est comparé à une moyenne départementale tirée par les pôles urbains : il reste affiché comme repère,
        # mais le besoin en santé se lit dans le zonage réglementaire des ARS (catégorie la plus déficitaire).
        for ind in d['indicateurs']:
            if ind['id'].startswith('apl_') and ind['classe'] is not None:
                ind['classe'] = 'repere'
    themes = []
    for code, nom in d['themes']:
        inds = [i for i in d['indicateurs'] if i['theme'] == code]
        score = sum({'fort': 2, 'modere': 1}.get(i['classe'], 0) for i in inds)
        atouts = sum({'tres_favorable': 2, 'favorable': 1}.get(i['classe'], 0) for i in inds)
        if code == 'sante' and zr:
            score = zr['score']
            if any(p['champ'] == 'zmed' and p['penurie_max'] for p in zr['generales'] + zr['propres']):
                atouts = 0  # pas de « point d'appui » santé dans une zone d'intervention prioritaire
        themes.append({'code': code, 'nom': nom, 'score': score, 'atouts': atouts,
                       'signaux': [i['id'] for i in sorted(inds, key=lambda i: -(i['ecart_dep'] or 0)) if i['classe'] in ('fort', 'modere')],
                       'favorables': [i['id'] for i in sorted(inds, key=lambda i: (i['ecart_dep'] or 0)) if i['classe'] in ('favorable', 'tres_favorable') and i['id'] in ATOUTS
                                      and not (code == 'sante' and zr and atouts == 0)]})
    d['analyse'] = {'reference': ref, 'seuils': SEUILS, 'effectif_min': EFFECTIF_MIN, 'zonage': zr,
                    'themes': themes,
                    'enjeux': [t['code'] for t in sorted(themes, key=lambda t: -t['score']) if t['score'] >= 2][:5]}
    if zr and zr['score'] >= 2 and 'sante' not in d['analyse']['enjeux']:
        d['analyse']['enjeux'] = d['analyse']['enjeux'][:4] + ['sante']  # un cumul de pénuries réglementaires reste un enjeu
    return d


def _ind(d, id_):
    return next((i for i in d['indicateurs'] if i['id'] == id_), None)


def phrase(d, ind, avec_fr=True):
    """« Taux de pauvreté : 26,0 % à Gien, contre 15,0 % dans le département et 15,9 % en France métropolitaine. »"""
    v = ind['valeurs']
    com = d['territoires']['COM']['nom']
    s = '%s : %s %s' % (ind['libelle'], F.valeur(ind, v.get('COM')), F.a_(com))
    comp = []
    if v.get('DEP') is not None:
        comp.append('%s dans le département' % F.valeur(ind, v['DEP'], court=True))
    if avec_fr and v.get('FR') is not None:
        fr = d.get('filosofi_france', 'France') if ind['source'] == 'FILO' else 'France'
        comp.append('%s en %s' % (F.valeur(ind, v['FR'], court=True), fr))
    if comp:
        s += ', contre ' + ' et '.join(comp)
    return s + '.'


def entre_parentheses(d, ind):
    """« (taux de pauvreté : 26,0 %, contre 15,0 % dans le département) »"""
    v = ind['valeurs']
    lib = ind['libelle'][0].lower() + ind['libelle'][1:]
    s = '%s : %s' % (lib, F.valeur(ind, v.get('COM')))
    if v.get('DEP') is not None:
        s += ', contre %s dans le département' % F.valeur(ind, v['DEP'], court=True)
    return '(' + s + ')'


def _liste(mots):
    mots = list(mots)
    return mots[0] if len(mots) == 1 else ', '.join(mots[:-1]) + ' et ' + mots[-1]


def phrases_zonage(d):
    """Deux à trois phrases : le manque général du département, puis la situation propre à la commune."""
    zr = (d.get('analyse') or {}).get('zonage') or zonage_resume(d)
    if not zr:
        return []
    com = d['territoires']['COM']['nom']
    dep = d['territoires']['DEP']['nom']
    out = []
    if zr['generales']:
        morceaux = ['%s\xa0%%%s en %s pour les %s' % (p['part_dep_penurie_max'], ' des habitants vivent' if k == 0 else '', p['libelle'].split(' (')[0], _court(p['profession']))
                    for k, p in enumerate(zr['generales'])]
        out.append('%s, %s (zonages de l’ARS) : ce manque concerne tout le département.' % (F.maj(F.dans_dep(dep)), _liste(morceaux)))
        com_gen = [p for p in zr['generales'] if p['penurie_max']]
        if com_gen:
            out.append('%s est classée ainsi pour %s.' % (com, _liste('les ' + _court(p['profession']) for p in com_gen)))
    pc = d.get('professionnels_commune')
    if pc is not None:
        libs = [('mg', 'médecin généraliste', 'médecins généralistes'), ('inf', 'infirmier libéral', 'infirmiers libéraux'),
                ('kine', 'kinésithérapeute', 'kinésithérapeutes'), ('dent', 'dentiste', 'dentistes'), ('sf', 'sage-femme', 'sages-femmes'),
                ('ortho', 'orthophoniste', 'orthophonistes'), ('psy', 'psychologue', 'psychologues')]
        pres = ['%s %s' % (F.nombre(pc[k]), pl if pc[k] > 1 else s) for k, s, pl in libs if pc.get(k)]
        abs_ = [pl for k, s, pl in libs if not pc.get(k)]
        if pres:
            out.append('Exercent %s : %s%s.' % (F.a_(com), _liste(pres), (' ; aucun professionnel installé pour les ' + _liste(abs_)) if abs_ else ''))
        else:
            out.append('Aucun médecin généraliste, infirmier libéral, kinésithérapeute, dentiste, sage-femme, orthophoniste ni psychologue libéral n’exerce %s : les habitants se soignent ailleurs.' % F.a_(com))
    am = d.get('ameli_mg_60') or {}
    if (am.get('DEP') or {}).get('part') is not None and (am.get('FR') or {}).get('part') is not None:
        out.append('%s, %s des médecins généralistes libéraux ont 60 ans ou plus (%s en France) : des départs en retraite sont à anticiper.'
                   % (F.maj(F.dans_dep(dep)), F.nombre(am['DEP']['part'], 1) + '\xa0%', F.nombre(am['FR']['part'], 1) + '\xa0%'))
    if zr['autres']:
        if zr['propres']:
            out.append('S’y ajoute, %s, la catégorie la plus déficitaire pour %d des %d autres professions suivies : %s.'
                       % (F.a_(com), zr['n'], len(zr['autres']), _liste('%s (%s)' % (_court(p['profession']), p['libelle'].split(' (')[0]) for p in zr['propres'])))
        else:
            out.append('Pour les %s, %s n’est pas dans la catégorie la plus déficitaire.' % (_liste(_court(p['profession']) for p in zr['autres']), com))
    return out


def phrases_sante(d):
    """Trois phrases simples : qui exerce sur place, le manque général, le manque propre à la commune."""
    zr = (d.get('analyse') or {}).get('zonage') or zonage_resume(d)
    com, dep = d['territoires']['COM']['nom'], d['territoires']['DEP']['nom']
    out = [p for p in phrases_zonage(d) if p.startswith('Exercent') or p.startswith('Aucun médecin')]
    if zr['generales']:
        out.append('Les %s manquent dans presque tout le département (%s).' % (_liste(_court(p['profession']) for p in zr['generales']), dep))
    if zr['propres']:
        out.append('%s, le manque est aussi au plus fort pour les %s.' % (F.maj(F.a_(com)), _liste(_court(p['profession']) for p in zr['propres'])))
    am = d.get('ameli_mg_60') or {}
    if (am.get('DEP') or {}).get('part') is not None:
        out.append('Des départs en retraite sont à anticiper : %s\xa0%% des généralistes libéraux du département ont 60 ans ou plus.' % F.nombre(am['DEP']['part']))
    return out[:4]


def premier_jet(d):
    """Rédaction automatique, factuelle, à relire et enrichir (format attendu par les livrables)."""
    t = d['territoires']
    com = t['COM']['nom']
    an = d['analyse']
    th = {x['code']: x for x in an['themes']}
    noms = dict(d['themes'])
    pop = _ind(d, 'pop')
    pl = _ind(d, 'pop_legale')
    resume = []
    if pop:
        evol = _ind(d, 'evol_pop')
        s = '%s compte %s habitants au recensement %s' % (com, F.nombre(pop['valeurs']['COM']), pop['millesime'])
        if evol and evol['valeurs'].get('COM') is not None:
            e = evol['valeurs']['COM']
            s += ' ; la population %s (%s depuis %s).' % ('baisse' if e < -0.1 else 'augmente' if e > 0.1 else 'est stable',
                                                         F.valeur(evol, e), evol['millesime'][:4])
        else:
            s += '.'
        resume.append(s)
    enjeux = []
    for code in an['enjeux']:
        if code == 'sante' and an.get('zonage'):
            ph = phrases_zonage(d)
            titre = 'L’accès aux soins y est plus fragile que dans le reste du département'
            enjeux.append({'theme': code, 'titre': titre, 'constats': ph[-1:] + ph[:1],
                           'questions': QUESTIONS.get(code, [])[:2], 'piste': PISTES.get(code)})
            resume.append('%s : la commune cumule %d pénuries de professionnels de santé en plus du manque général du département.' % (titre, an['zonage']['n']))
            continue
        sig = [_ind(d, i) for i in th[code]['signaux']][:3]
        if not sig:
            continue
        principal = sig[0]
        titre = {
            'revenus': 'La pauvreté et les bas revenus sont plus présents qu’ailleurs',
            'insertion': 'L’accès à l’emploi et à la formation est plus difficile',
            'menages': 'Les familles et les personnes seules appellent une attention particulière',
            'logement': 'Le logement et la mobilité pèsent sur les ménages',
            'enfance': 'Les familles avec jeunes enfants disposent de moins de ressources ou de solutions',
            'age': 'Le vieillissement et l’isolement des aînés appellent une vigilance',
            'sante': 'L’accès aux soins de proximité est fragile',
            'handicap': 'Le handicap concerne davantage de foyers qu’ailleurs',
            'services': 'L’accès aux droits et aux services de proximité est à consolider',
            'demo': 'La population évolue plus défavorablement que le département',
        }.get(code, noms[code])
        enjeux.append({'theme': code, 'titre': titre,
                       'constats': [clair.phrase(d, i) or phrase(d, i) for i in sig],
                       'questions': QUESTIONS.get(code, [])[:2],
                       'piste': PISTES.get(code)})
        resume.append('%s %s.' % (titre, entre_parentheses(d, principal)))
    atouts = []
    for x in sorted(an['themes'], key=lambda x: -x['atouts']):
        for i in x['favorables'][:1]:
            ind = _ind(d, i)
            if ind and len(atouts) < 3:
                atouts.append(phrase(d, ind, avec_fr=False))
    fav = [_ind(d, i) for x in sorted(an['themes'], key=lambda x: -x['atouts']) for i in x['favorables'][:1]]
    if fav:
        resume.append('Points d’appui : ' + ' ; '.join(entre_parentheses(d, i)[1:-1] for i in fav[:2]) + '.')
    if pl and pl['valeurs'].get('COM') is not None:
        hab = F.nombre(pl['valeurs']['COM'])
        if pl['valeurs']['COM'] >= 1500:
            resume.append('Avec %s habitants (population totale légale), %s doit disposer d’un CCAS, qui présente son analyse des besoins sociaux avant le 31 décembre 2027.' % (hab, com))
        elif (d.get('ccas') or {}).get('statut') == 'actif':
            resume.append('Avec %s habitants (population totale légale), la commune n’est pas tenue d’avoir un CCAS, mais elle en a un : il présente son analyse des besoins sociaux avant le 31 décembre 2027.' % hab)
        else:
            resume.append('Avec %s habitants (population totale légale), la commune peut disposer d’un CCAS sans y être tenue ; si elle en a un, l’ABS est obligatoire.' % hab)
    themes = {}
    for code, nom in d['themes']:
        com_ = phrases_sante(d) if code == 'sante' and an.get('zonage') else clair.phrases(d, code)
        themes[code] = {'message': clair.titre(d, code), 'commentaire': com_}
    return {
        'titre': 'Analyse des besoins sociaux %s' % F.de_(com),
        'sous_titre': 'Diagnostic sociodémographique · mandat 2026-2032',
        'resume': resume[:7],
        'enjeux': enjeux,
        'atouts': atouts,
        'sans_enjeu': '' if enjeux else ('Les données publiques ne font pas ressortir d’écart marqué avec le département. Les priorités viendront de la concertation, '
                                         'des données d’activité du CCAS et des points de vigilance%s.' % (
                                             ' : ' + _liste(noms[x['code']].lower() for x in an['themes'] if x['score'] == 1) if any(x['score'] == 1 for x in an['themes']) else '')),
        'themes': themes,
        'pistes': [{'theme': e['theme'], 'texte': e['piste']} for e in enjeux if e.get('piste')],
        'partenaires': PARTENAIRES,
        'questions': {c: QUESTIONS.get(c, []) for c, _ in d['themes']},
        'qualitatif': [],
        'auteur': ('CIAS %s' if t['COM'].get('type') == 'EPCI' else 'Commune %s' if (pl and (pl['valeurs'].get('COM') or 0) < 1500 and (d.get('ccas') or {}).get('statut') != 'actif') else 'CCAS %s') % F.de_(com),
        'mention': '',
        'statut': 'premier jet automatique : à relire',
    }
