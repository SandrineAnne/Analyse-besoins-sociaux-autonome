"""Collecte de toutes les sources et calcul du catalogue d'indicateurs à 4 échelles.

Échelles : COM (commune), EPCI (intercommunalité), DEP (département), FR (France ;
France métropolitaine pour Filosofi). Chaque indicateur garde sa source, son millésime,
son numérateur et son dénominateur, pour que chaque chiffre du rapport soit vérifiable.
"""
import datetime
import traceback
from concurrent.futures import ThreadPoolExecutor

from . import ouvertes
from . import geo, melodi, caf, autres, VERSION
from .reseau import ErreurSource

NIVEAUX = ('COM', 'EPCI', 'DEP', 'FR')

THEMES = [
    ('demo', 'Démographie'),
    ('menages', 'Ménages et familles'),
    ('revenus', 'Revenus et pauvreté'),
    ('insertion', 'Emploi, insertion et formation'),
    ('logement', 'Logement et mobilité'),
    ('enfance', 'Petite enfance, enfance et jeunesse'),
    ('age', 'Vieillissement et autonomie'),
    ('handicap', 'Handicap'),
    ('sante', 'Santé et accès aux soins'),
    ('services', 'Accès aux droits et aux services'),
]

SOURCES = {
    'RP': {'nom': 'Insee, recensement de la population', 'url': 'https://api.insee.fr/melodi', 'licence': 'Licence ouverte Etalab 2.0'},
    'FILO': {'nom': 'Insee, Filosofi (revenus localisés sociaux et fiscaux)', 'url': 'https://api.insee.fr/melodi', 'licence': 'Licence ouverte Etalab 2.0'},
    'POPREF': {'nom': 'Insee, populations légales', 'url': 'https://api.insee.fr/melodi', 'licence': 'Licence ouverte Etalab 2.0'},
    'EC': {'nom': 'Insee, état civil (naissances et décès domiciliés)', 'url': 'https://api.insee.fr/melodi', 'licence': 'Licence ouverte Etalab 2.0'},
    'BPE': {'nom': 'Insee, base permanente des équipements', 'url': 'https://api.insee.fr/melodi', 'licence': 'Licence ouverte Etalab 2.0'},
    'CAF': {'nom': 'CNAF, allocataires et prestations par commune (data.caf.fr)', 'url': 'https://data.caf.fr', 'licence': 'Licence ouverte Etalab 2.0'},
    'CAFPE': {'nom': 'CNAF, taux de couverture en accueil du jeune enfant (data.caf.fr)', 'url': 'https://data.caf.fr', 'licence': 'Licence ouverte Etalab 2.0'},
    'ZON': {'nom': 'ARS, zonages des professionnels de santé libéraux (DataSanté)', 'url': 'https://www.data.gouv.fr/datasets/69bd265e2545e17d2d65fd37/', 'licence': 'Licence ouverte Etalab 2.0'},
    'APL': {'nom': 'DREES, accessibilité potentielle localisée (APL) aux professionnels de santé', 'url': 'https://data.drees.solidarites-sante.gouv.fr', 'licence': 'Licence ouverte Etalab 2.0'},
    'IPS': {'nom': 'Ministère de l’Éducation nationale, indices de position sociale des écoles et collèges', 'url': 'https://data.education.gouv.fr', 'licence': 'Licence ouverte Etalab 2.0'},
    'QPV': {'nom': 'ANCT, quartiers prioritaires de la politique de la ville 2024 (Caisse des Dépôts)', 'url': 'https://opendata.caissedesdepots.fr', 'licence': 'Licence ouverte Etalab 2.0'},
    'ANN': {'nom': 'DILA, annuaire de l’administration (Service-public)', 'url': 'https://api-lannuaire.service-public.gouv.fr', 'licence': 'Licence ouverte Etalab 2.0'},
    'GEO': {'nom': 'geo.api.gouv.fr (découpage administratif)', 'url': 'https://geo.api.gouv.fr', 'licence': 'Licence ouverte Etalab 2.0'},
}

# Équipements de la base permanente utiles à l'action sociale (code BPE, libellé, thème)
EQUIPEMENTS = [
    ('A128', 'France services', 'services'), ('A122', 'France Travail (agence ou point relais)', 'services'),
    ('A129', 'Mairie', 'services'), ('A206', 'Bureau de poste', 'services'), ('A207', 'Relais poste', 'services'), ('A208', 'Agence postale', 'services'),
    ('A124', 'Maison de justice et du droit', 'services'), ('A126', 'Point d’accès au droit (CDAD)', 'services'),
    ('D506', 'Centre social', 'services'), ('D508', 'Espace de vie sociale', 'services'), ('D507', 'Médiation familiale', 'services'),
    ('D502', 'Établissement d’accueil du jeune enfant', 'enfance'), ('D509', 'Micro-crèche', 'enfance'), ('D504', 'Relais petite enfance', 'enfance'),
    ('D503', 'Lieu d’accueil enfants-parents', 'enfance'), ('D505', 'Accueil de loisirs sans hébergement', 'enfance'), ('D115', 'Protection maternelle et infantile (PMI)', 'enfance'),
    ('D701', 'Protection de l’enfance : hébergement', 'enfance'), ('D702', 'Protection de l’enfance : action éducative', 'enfance'),
    ('D401', 'Personnes âgées : hébergement', 'age'), ('D402', 'Personnes âgées : soins à domicile', 'age'), ('D403', 'Personnes âgées : services d’aide', 'age'),
    ('D601', 'Enfants handicapés : hébergement', 'age'), ('D602', 'Enfants handicapés : services à domicile ou ambulatoires', 'age'),
    ('D603', 'Adultes handicapés : accueil, hébergement', 'age'), ('D604', 'Adultes handicapés : services d’aide', 'age'), ('D605', 'Travail protégé (ESAT)', 'age'), ('D606', 'Adultes handicapés : soins à domicile', 'age'),
    ('D703', 'Centre d’hébergement et de réinsertion sociale', 'insertion'), ('D710', 'Autre hébergement pour adultes et familles en difficulté', 'insertion'), ('D711', 'Aide aux femmes en situation de vulnérabilité', 'insertion'),
    ('D265', 'Médecin généraliste', 'sante'), ('D281', 'Infirmier', 'sante'), ('D279', 'Masseur-kinésithérapeute', 'sante'), ('D277', 'Chirurgien-dentiste', 'sante'),
    ('D307', 'Pharmacie', 'sante'), ('D113', 'Maison de santé pluridisciplinaire', 'sante'), ('D108', 'Centre de santé', 'sante'), ('D106', 'Urgences', 'sante'),
    ('D109', 'Structure psychiatrique en ambulatoire', 'sante'), ('D114', 'Prise en charge des addictions', 'sante'),
    ('E107', 'Gare d’intérêt national', 'logement'), ('E108', 'Gare d’intérêt régional', 'logement'),
]


def _ratio(a, b, mult=100.0):
    if a is None or b in (None, 0):
        return None
    return a / b * mult


def _somme(*v):
    if any(x is None for x in v):
        return None
    return sum(v)


def _taux_annuel(a, b, ans):
    if a is None or not b or not ans:
        return None
    return ((a / b) ** (1.0 / ans) - 1) * 100


class Catalogue:
    def __init__(self):
        self.liste = []

    def ajouter(self, id_, theme, libelle, unite, sens, source, millesime, valeurs, definition, num=None, den=None, type_='taux', note=None):
        self.liste.append({
            'id': id_, 'theme': theme, 'libelle': libelle, 'unite': unite, 'sens': sens, 'source': source,
            'millesime': millesime, 'definition': definition, 'type': type_, 'note': note,
            'valeurs': {n: (None if valeurs.get(n) is None else round(float(valeurs[n]), 4)) for n in NIVEAUX},
            'numerateur': {n: (None if not num or num.get(n) is None else round(float(num[n]), 2)) for n in NIVEAUX},
            'denominateur': {n: (None if not den or den.get(n) is None else round(float(den[n]), 2)) for n in NIVEAUX},
        })


def collecter(insee, journal=print):
    """Télécharge les sources et renvoie le dictionnaire complet des données de l'ABS."""
    t = geo.territoire(insee)
    journal('Commune : %s (%s) · %s · %s' % (t['COM']['nom'], insee, (t['EPCI'] or {}).get('nom', 'sans EPCI'), t['DEP']['nom']))
    erreurs = {}

    def charger(nom, fonction):
        try:
            return nom, fonction()
        except Exception as e:
            erreurs[nom] = '%s : %s' % (type(e).__name__, str(e)[:300])
            return nom, None

    taches = {
        'POP': lambda: melodi.Jeu('POP', t), 'MEN': lambda: melodi.Jeu('MEN', t), 'MENC': lambda: melodi.Jeu('MENC', t),
        'FAM': lambda: melodi.Jeu('FAM', t), 'LOG': lambda: melodi.Jeu('LOG', t), 'LOGC': lambda: melodi.Jeu('LOGC', t),
        'EMP': lambda: melodi.Jeu('EMP', t), 'DIP': lambda: melodi.Jeu('DIP', t), 'FILO': lambda: melodi.Jeu('FILO', t),
        'POPREF': lambda: melodi.Jeu('POPREF', t), 'NAIS': lambda: melodi.Jeu('NAIS', t), 'DECES': lambda: melodi.Jeu('DECES', t),
        'BPE': lambda: melodi.Jeu('BPE', t),
        'CAF_DATES': lambda: caf.dates('s_ben_com_f', t),
        'CAFPE': lambda: caf.petite_enfance(t),
        'APL': lambda: autres.apl(t), 'IPS': lambda: autres.ips(t), 'QPV': lambda: autres.qpv(t), 'ANN': lambda: autres.annuaire(t),
        'ZON': lambda: autres.zonage_sante(t),
    }
    with ThreadPoolExecutor(max_workers=6) as ex:
        R = dict(ex.map(lambda kv: charger(*kv), taches.items()))
    journal('Sources Insee, DREES, Éducation nationale, QPV et annuaire lues%s.' % (' (indisponibles : %s)' % ', '.join(sorted(erreurs)) if erreurs else ''))

    # --- CAF : dernière date et date de comparaison (4 ans avant) ---
    dates = R.get('CAF_DATES') or []
    caf_d = dates[-1] if dates else None
    caf_avant = next((d for d in dates if d.startswith(str(int(caf_d[:4]) - 4))), dates[0] if dates else None) if caf_d else None
    C = {}
    if caf_d:
        champs = ['indfoy_ndur', 'indnbp_ndur', 'indfoy_rsa', 'indfoy_ppa', 'indfoy_ndural', 'indfoy_ndurins', 'indfoy_asf', 'indfoy_af', 'indfoy_ndurpaje']
        jobs = {
            'BEN': lambda: caf.sommes('s_ben_com_f', champs, t, caf_d),
            'BEN_AVANT': lambda: caf.sommes('s_ben_com_f', ['indfoy_rsa', 'indfoy_ndur'], t, caf_avant),
            'QF400': lambda: caf.sommes('ndur_s_qf_400_com_f', ['indfoy_ndur'], t, caf_d, filtre='qf_400 = "Moins de 400 euros"'),
            'MONO': lambda: caf.sommes('s_sitfam_com_f', ['indfoy_ndur'], t, caf_d, filtre='sitfam = "Seul avec enfant à charge"'),
            'ISOLES': lambda: caf.sommes('s_sitfam_com_f', ['indfoy_ndur'], t, caf_d, filtre='sitfam = "Seul sans enfant à charge"'),
            'AGE60': lambda: caf.sommes('s_age_10_com_f', ['indfoy_ndur'], t, caf_d, filtre='age_10 = "60 ans ou plus"'),
        }
        with ThreadPoolExecutor(max_workers=6) as ex:
            res = dict(ex.map(lambda kv: charger('CAF_' + kv[0], kv[1]), jobs.items()))
        C = {k[4:]: v for k, v in res.items()}
        journal('Données CAF au %s lues.' % caf_d[:7])

    cat = Catalogue()
    niv = [n for n in NIVEAUX if n != 'EPCI' or t.get('EPCI')]

    def J(nom):
        return R.get(nom)

    def val(jeu, n, **d):
        j = J(jeu)
        return j.valeur(n, **d) if j else None

    def par_niveau(f):
        return {n: f(n) for n in niv}

    def mil(jeu):
        j = J(jeu)
        return j.derniere() if j else None

    rp = mil('POP') or '2023'
    rp_avant = None
    if J('POP'):
        p = [x for x in J('POP').periodes() if x != rp]
        rp_avant = p[-1] if p else None

    # --- Démographie ---
    pop = par_niveau(lambda n: val('POP', n, AGE='_T', SEX='_T'))
    pop_av = par_niveau(lambda n: val('POP', n, AGE='_T', SEX='_T', TIME_PERIOD=rp_avant)) if rp_avant else {}
    cat.ajouter('pop', 'demo', 'Population (recensement)', 'habitants', 0, 'RP', rp, pop, 'Population municipale du recensement.', type_='nombre')
    pl = par_niveau(lambda n: val('POPREF', n, POPREF_MEASURE='PTOT'))
    if any(v is not None for v in pl.values()):
        cat.ajouter('pop_legale', 'demo', 'Population totale légale', 'habitants', 0, 'POPREF', mil('POPREF'), pl,
                    'Population totale en vigueur (municipale + comptée à part) : c’est elle qui fixe le seuil de 1 500 habitants.', type_='nombre')
    if rp_avant:
        ans = int(rp) - int(rp_avant)
        cat.ajouter('evol_pop', 'demo', 'Évolution annuelle de la population', '% par an', 0, 'RP', '%s-%s' % (rp_avant, rp),
                    par_niveau(lambda n: _taux_annuel(pop.get(n), pop_av.get(n), ans)), 'Taux de variation annuel moyen de la population.', type_='evolution')
    for a, lib, s in (('Y_LT20', 'Part des moins de 20 ans', 0), ('Y_GE65', 'Part des 65 ans ou plus', 0)):
        num = par_niveau(lambda n, a=a: val('POP', n, AGE=a, SEX='_T'))
        cat.ajouter('part_' + a.lower(), 'demo', lib, '%', s, 'RP', rp, par_niveau(lambda n: _ratio(num.get(n), pop.get(n))), lib + ' dans la population.', num, pop)
    m20 = par_niveau(lambda n: val('POP', n, AGE='Y_LT20', SEX='_T'))
    p65 = par_niveau(lambda n: val('POP', n, AGE='Y_GE65', SEX='_T'))
    cat.ajouter('ind_vieil', 'demo', 'Indice de vieillissement', 'pour 100 jeunes', 0, 'RP', rp, par_niveau(lambda n: _ratio(p65.get(n), m20.get(n))),
                'Nombre de personnes de 65 ans ou plus pour 100 personnes de moins de 20 ans.', p65, m20, type_='indice')
    for jeu, id_, lib in (('NAIS', 'natalite', 'Taux de natalité'), ('DECES', 'mortalite', 'Taux de mortalité')):
        if J(jeu):
            an = J(jeu).derniere()
            nb = par_niveau(lambda n, jeu=jeu, an=an: val(jeu, n, TIME_PERIOD=an))
            cat.ajouter(id_, 'demo', lib, '‰', 0, 'EC', an, par_niveau(lambda n: _ratio(nb.get(n), pop.get(n), 1000)),
                        '%s domiciliés en %s pour 1 000 habitants (population du recensement %s).' % ('Naissances' if jeu == 'NAIS' else 'Décès', an, rp), nb, pop)

    # --- Ménages et familles ---
    men = par_niveau(lambda n: val('MENC', n, TPH='_T', RP_MEASURE='DWELLINGS', PCS='_T', OCS='DW_MAIN'))
    cat.ajouter('menages', 'menages', 'Nombre de ménages', 'ménages', 0, 'RP', mil('MENC') or rp, men, 'Ménages (résidences principales).', type_='nombre')
    seuls = par_niveau(lambda n: val('MENC', n, TPH='11', RP_MEASURE='DWELLINGS', PCS='_T', OCS='DW_MAIN'))
    cat.ajouter('menages_seuls', 'menages', 'Ménages d’une seule personne', '%', 1, 'RP', mil('MENC') or rp, par_niveau(lambda n: _ratio(seuls.get(n), men.get(n))),
                'Part des ménages composés d’une personne vivant seule.', seuls, men)
    mono = par_niveau(lambda n: val('FAM', n, TFN='1', NCH='_T', RP_MEASURE='NBFAM'))
    coupl = par_niveau(lambda n: val('FAM', n, TFN='22', NCH='_T', RP_MEASURE='NBFAM'))
    avec = {n: _somme(mono.get(n), coupl.get(n)) for n in niv}
    cat.ajouter('familles_mono', 'menages', 'Familles monoparentales', '% des familles avec enfants', 1, 'RP', mil('FAM') or rp,
                par_niveau(lambda n: _ratio(mono.get(n), avec.get(n))), 'Familles monoparentales parmi les familles avec enfant(s) de moins de 25 ans.', mono, avec)
    nb3 = par_niveau(lambda n: _somme(val('FAM', n, NCH='CH3_Y_LT25', TFN='_T', RP_MEASURE='NBFAM'), val('FAM', n, NCH='CH_GE4_Y_LT25', TFN='_T', RP_MEASURE='NBFAM')))
    fam_t = par_niveau(lambda n: val('FAM', n, NCH='_T', TFN='_T', RP_MEASURE='NBFAM'))
    fam0 = par_niveau(lambda n: val('FAM', n, NCH='CH0_Y_LT25', TFN='_T', RP_MEASURE='NBFAM'))
    fam_enf = {n: (fam_t.get(n) - fam0.get(n)) if fam_t.get(n) is not None and fam0.get(n) is not None else None for n in niv}
    cat.ajouter('familles_nomb', 'menages', 'Familles nombreuses (3 enfants ou plus)', '% des familles avec enfants', 0, 'RP', mil('FAM') or rp,
                par_niveau(lambda n: _ratio(nb3.get(n), fam_enf.get(n))), 'Familles avec 3 enfants ou plus de moins de 25 ans, parmi les familles avec enfants.', nb3, fam_enf)

    # --- Revenus et pauvreté (Filosofi) ---
    fm = mil('FILO')
    for code, id_, lib, u, s, defi in (
            ('MED_SL', 'niveau_vie_median', 'Niveau de vie médian', '€ par an', -1, 'Revenu disponible par unité de consommation partageant la population en deux moitiés.'),
            ('PR_MD60', 'taux_pauvrete', 'Taux de pauvreté', '%', 1, 'Part des personnes vivant sous le seuil de pauvreté (60 % du niveau de vie médian national).'),
            ('D1_SL', 'd1', 'Niveau de vie des 10 % les plus modestes (1er décile)', '€ par an', -1, 'Niveau de vie au-dessous duquel se situent les 10 % les plus modestes.'),
            ('IR_D9_D1_SL', 'interdecile', 'Écart de niveau de vie (rapport D9/D1)', 'rapport', 1, 'Rapport entre le niveau de vie plancher des 10 % les plus aisés et le plafond des 10 % les plus modestes.'),
            ('S_SOC_BEN_DI', 'part_prestations', 'Part des prestations sociales dans le revenu', '%', 1, 'Part des prestations sociales (familiales, logement, minima sociaux) dans le revenu disponible.'),
            ('S_SOC_BEN_DI_MIN_SOC', 'part_minima', 'Part des minima sociaux dans le revenu', '%', 1, 'Part des minima sociaux dans le revenu disponible.'),
            ('S_RET_PEN_DI', 'part_pensions', 'Part des pensions et retraites dans le revenu', '%', 0, 'Part des pensions, retraites et rentes dans le revenu disponible.')):
        v = par_niveau(lambda n, code=code: val('FILO', n, FILOSOFI_MEASURE=code))
        cat.ajouter(id_, 'revenus', lib, u, s, 'FILO', fm, v, defi, type_='niveau' if '€' in u or u == 'rapport' else 'taux',
                    note='France métropolitaine pour la comparaison nationale.' if J('FILO') and J('FILO').france_metro else None)
    # --- CAF ---
    B = C.get('BEN') or {}
    B4 = C.get('BEN_AVANT') or {}
    cd = (caf_d or '')[:7]

    def b(cle, n, src=B):
        return (src.get(n) or {}).get(cle)
    alloc = par_niveau(lambda n: b('indfoy_ndur', n))
    if B:
        cat.ajouter('allocataires', 'revenus', 'Foyers allocataires de la CAF', 'foyers', 0, 'CAF', cd, alloc, 'Foyers percevant au moins une prestation de la CAF (régime général).', type_='nombre')
        cat.ajouter('couverture_caf', 'revenus', 'Population couverte par la CAF', '% des habitants', 0, 'CAF', cd,
                    par_niveau(lambda n: _ratio(b('indnbp_ndur', n), pop.get(n))), 'Personnes couvertes (allocataires, conjoints, enfants) rapportées à la population du recensement.',
                    par_niveau(lambda n: b('indnbp_ndur', n)), pop)
        qf = par_niveau(lambda n: ((C.get('QF400') or {}).get(n) or {}).get('indfoy_ndur'))
        cat.ajouter('alloc_qf400', 'revenus', 'Allocataires à très bas revenus (quotient familial < 400 €)', '% des allocataires', 1, 'CAF', cd,
                    par_niveau(lambda n: _ratio(qf.get(n), alloc.get(n))), 'Foyers allocataires dont le quotient familial CAF est inférieur à 400 € par mois.', qf, alloc)
        for cle, id_, lib, defi in (('indfoy_rsa', 'rsa', 'Foyers bénéficiaires du RSA', 'Foyers allocataires percevant le revenu de solidarité active, pour 100 ménages.'),
                                    ('indfoy_ppa', 'ppa', 'Foyers bénéficiaires de la prime d’activité', 'Foyers allocataires percevant la prime d’activité, pour 100 ménages.'),
                                    ('indfoy_ndural', 'aides_logement', 'Foyers bénéficiaires d’une aide au logement', 'Foyers percevant une aide au logement (APL, ALF, ALS), pour 100 ménages.')):
            nb = par_niveau(lambda n, cle=cle: b(cle, n))
            cat.ajouter(id_, 'logement' if id_ == 'aides_logement' else 'insertion', lib, 'pour 100 ménages', 1, 'CAF', cd,
                        par_niveau(lambda n: _ratio(nb.get(n), men.get(n))), defi + ' Ménages : recensement %s.' % rp, nb, men)
        if B4:
            r4 = par_niveau(lambda n: b('indfoy_rsa', n, B4))
            r0 = par_niveau(lambda n: b('indfoy_rsa', n))
            cat.ajouter('evol_rsa', 'insertion', 'Évolution des foyers au RSA', '%', 1, 'CAF', '%s-%s' % (caf_avant[:4], cd[:4]),
                        par_niveau(lambda n: None if not r4.get(n) or r0.get(n) is None else (r0[n] / r4[n] - 1) * 100),
                        'Variation du nombre de foyers bénéficiaires du RSA entre %s et %s.' % (caf_avant[:7], cd), r0, r4, type_='evolution')
        mo = par_niveau(lambda n: ((C.get('MONO') or {}).get(n) or {}).get('indfoy_ndur'))
        cat.ajouter('alloc_mono', 'menages', 'Allocataires parents isolés', '% des allocataires', 1, 'CAF', cd,
                    par_niveau(lambda n: _ratio(mo.get(n), alloc.get(n))), 'Foyers allocataires composés d’un parent seul avec enfant(s) à charge.', mo, alloc)
        iso = par_niveau(lambda n: ((C.get('ISOLES') or {}).get(n) or {}).get('indfoy_ndur'))
        cat.ajouter('alloc_isoles', 'menages', 'Allocataires isolés sans enfant', '% des allocataires', 0, 'CAF', cd,
                    par_niveau(lambda n: _ratio(iso.get(n), alloc.get(n))), 'Foyers allocataires composés d’une personne seule sans enfant à charge.', iso, alloc)

    # --- Emploi, insertion, formation ---
    em = mil('EMP') or rp
    act = par_niveau(lambda n: val('EMP', n, EMPSTA_ENQ='1T2', AGE='Y15T64', SEX='_T', EDUC='_T'))
    cho = par_niveau(lambda n: val('EMP', n, EMPSTA_ENQ='2', AGE='Y15T64', SEX='_T', EDUC='_T'))
    tot = par_niveau(lambda n: val('EMP', n, EMPSTA_ENQ='_T', AGE='Y15T64', SEX='_T', EDUC='_T'))
    cat.ajouter('chomage', 'insertion', 'Taux de chômage des 15-64 ans', '%', 1, 'RP', em, par_niveau(lambda n: _ratio(cho.get(n), act.get(n))),
                'Chômeurs au sens du recensement (déclaration des personnes) parmi les actifs de 15 à 64 ans.', cho, act)
    actj = par_niveau(lambda n: val('EMP', n, EMPSTA_ENQ='1T2', AGE='Y15T24', SEX='_T', EDUC='_T'))
    choj = par_niveau(lambda n: val('EMP', n, EMPSTA_ENQ='2', AGE='Y15T24', SEX='_T', EDUC='_T'))
    cat.ajouter('chomage_jeunes', 'insertion', 'Taux de chômage des 15-24 ans', '%', 1, 'RP', em, par_niveau(lambda n: _ratio(choj.get(n), actj.get(n))),
                'Chômeurs de 15 à 24 ans parmi les actifs du même âge (recensement).', choj, actj)
    cat.ajouter('activite', 'insertion', 'Taux d’activité des 15-64 ans', '%', -1, 'RP', em, par_niveau(lambda n: _ratio(act.get(n), tot.get(n))),
                'Actifs (en emploi ou au chômage) parmi les 15-64 ans.', act, tot)
    sd = par_niveau(lambda n: val('DIP', n, EDUC='001T100_RP', SEX='_T', AGE='Y_GE15'))
    dt = par_niveau(lambda n: val('DIP', n, EDUC='_T', SEX='_T', AGE='Y_GE15'))
    cat.ajouter('sans_diplome', 'insertion', 'Personnes sans diplôme', '% des 15 ans ou plus non scolarisés', 1, 'RP', mil('DIP') or rp,
                par_niveau(lambda n: _ratio(sd.get(n), dt.get(n))), 'Personnes non scolarisées de 15 ans ou plus sans diplôme ou titulaires au plus du certificat d’études.', sd, dt)

    # --- Logement et mobilité ---
    lm = mil('LOG') or rp
    rpr = par_niveau(lambda n: val('LOG', n, OCS='DW_MAIN', RP_MEASURE='DWELLINGS'))
    for tsh, id_, lib, s in (('100', 'proprietaires', 'Ménages propriétaires', 0), ('211', 'locataires_prive', 'Ménages locataires du parc privé', 0),
                             ('221', 'locataires_hlm', 'Ménages locataires d’un logement social', 0)):
        nb = par_niveau(lambda n, tsh=tsh: val('LOG', n, OCS='DW_MAIN', TSH=tsh, RP_MEASURE='DWELLINGS'))
        cat.ajouter(id_, 'logement', lib, '% des résidences principales', s, 'RP', lm, par_niveau(lambda n: _ratio(nb.get(n), rpr.get(n))), lib + ' (statut d’occupation).', nb, rpr)
    vac = par_niveau(lambda n: val('LOG', n, OCS='DW_VAC', RP_MEASURE='DWELLINGS'))
    lt = par_niveau(lambda n: val('LOG', n, OCS='_T', RP_MEASURE='DWELLINGS'))
    cat.ajouter('vacance', 'logement', 'Logements vacants', '% des logements', 1, 'RP', lm, par_niveau(lambda n: _ratio(vac.get(n), lt.get(n))), 'Part des logements inoccupés.', vac, lt)
    sv = par_niveau(lambda n: val('LOG', n, OCS='DW_MAIN', CARS='C0', RP_MEASURE='DWELLINGS'))
    cat.ajouter('sans_voiture', 'logement', 'Ménages sans voiture', '% des ménages', 1, 'RP', lm, par_niveau(lambda n: _ratio(sv.get(n), rpr.get(n))),
                'Ménages ne disposant d’aucune voiture : indicateur de dépendance aux transports collectifs et de risque d’isolement.', sv, rpr)
    anc = par_niveau(lambda n: _somme(*[val('LOG', n, OCS='DW_MAIN', BUILD_END=b_, RP_MEASURE='DWELLINGS') for b_ in ('Y_LT1919', 'Y1919T1945', 'Y1946T1970')]))
    dat = par_niveau(lambda n: val('LOG', n, OCS='DW_MAIN', BUILD_END='Y_LT2021', RP_MEASURE='DWELLINGS'))
    cat.ajouter('log_avant1971', 'logement', 'Résidences principales construites avant 1971', '%', 1, 'RP', lm, par_niveau(lambda n: _ratio(anc.get(n), dat.get(n))),
                'Logements antérieurs aux premières réglementations thermiques (parmi ceux dont l’époque de construction est connue) : repère pour la précarité énergétique.', anc, dat)
    so = par_niveau(lambda n: _somme(val('LOGC', n, OCC_IND='MOD_OVER_OCC', OCS='DW_MAIN', RP_MEASURE='DWELLINGS'), val('LOGC', n, OCC_IND='SEV_OVER_OCC', OCS='DW_MAIN', RP_MEASURE='DWELLINGS')))
    lc = par_niveau(lambda n: val('LOGC', n, OCC_IND='_T', OCS='DW_MAIN', RP_MEASURE='DWELLINGS'))
    cat.ajouter('suroccupation', 'logement', 'Résidences principales suroccupées', '%', 1, 'RP', mil('LOGC') or rp, par_niveau(lambda n: _ratio(so.get(n), lc.get(n))),
                'Logements où il manque au moins une pièce par rapport à la composition du ménage (norme Insee).', so, lc)

    # --- Enfance ---
    PE, pe_an = (R.get('CAFPE') or ({}, None))
    if PE:
        cat.ajouter('accueil_jeune_enfant', 'enfance', 'Places d’accueil du jeune enfant', 'pour 100 enfants de moins de 3 ans', -1, 'CAFPE', str(pe_an or ''),
                    {n: (PE.get(n) or {}).get('tx') for n in niv}, 'Capacité théorique d’accueil (crèches, assistants maternels, garde à domicile, préscolarisation) pour 100 enfants de moins de 3 ans.')
    IP = R.get('IPS') or {}
    pub = [e['ips'] for e in IP.get('ecoles', []) if e.get('ips') is not None and str(e.get('secteur', '')).startswith('public')]
    if pub:
        cat.ajouter('ips_ecoles', 'enfance', 'Indice de position sociale moyen des écoles publiques', 'indice', -1, 'IPS', (IP.get('rentree') or {}).get('ecoles'),
                    {'COM': sum(pub) / len(pub), 'EPCI': IP.get('moyenne_epci'), 'DEP': (IP.get('reference') or {}).get('DEP'), 'FR': (IP.get('reference') or {}).get('FR')},
                    'Moyenne simple des IPS des écoles publiques du territoire ; plus l’indice est bas, plus le milieu social des familles est défavorisé.', type_='indice')

    # --- Vieillissement ---
    p80 = par_niveau(lambda n: val('POP', n, AGE='Y_GE80', SEX='_T'))
    cat.ajouter('part_80plus', 'age', 'Part des 80 ans ou plus', '%', 1, 'RP', rp, par_niveau(lambda n: _ratio(p80.get(n), pop.get(n))), 'Personnes de 80 ans ou plus dans la population.', p80, pop)
    if rp_avant:
        p80a = par_niveau(lambda n: val('POP', n, AGE='Y_GE80', SEX='_T', TIME_PERIOD=rp_avant))
        cat.ajouter('evol_80plus', 'age', 'Évolution du nombre de 80 ans ou plus', '%', 1, 'RP', '%s-%s' % (rp_avant, rp),
                    par_niveau(lambda n: None if not p80a.get(n) or p80.get(n) is None else (p80[n] / p80a[n] - 1) * 100),
                    'Variation du nombre de personnes de 80 ans ou plus entre les deux recensements.', p80, p80a, type_='evolution')
    for age, id_, lib in (('Y_GE80', 'seuls_80plus', 'Personnes de 80 ans ou plus vivant seules'), ('Y65T79', 'seuls_65_79', 'Personnes de 65 à 79 ans vivant seules')):
        s1 = par_niveau(lambda n, age=age: val('MEN', n, AGE=age, RP_MEASURE='ONEPERS', NOC='P1', OCS='DW_MAIN'))
        s2 = par_niveau(lambda n, age=age: val('MEN', n, AGE=age, RP_MEASURE='DWELLINGS_POPSIZE', OCS='DW_MAIN'))
        cat.ajouter(id_, 'age', lib, '%', 1, 'RP', mil('MEN') or rp, par_niveau(lambda n: _ratio(s1.get(n), s2.get(n))), lib + ', parmi celles qui vivent en logement ordinaire.', s1, s2)
    a60 = par_niveau(lambda n: ((C.get('AGE60') or {}).get(n) or {}).get('indfoy_ndur'))
    if any(a60.values()):
        cat.ajouter('alloc_60plus', 'age', 'Allocataires CAF de 60 ans ou plus', '% des allocataires', 0, 'CAF', cd,
                    par_niveau(lambda n: _ratio(a60.get(n), alloc.get(n))), 'Allocataires de 60 ans ou plus (le plus souvent bénéficiaires d’une aide au logement).', a60, alloc)

    # --- Santé ---
    A = R.get('APL') or {}
    for cle, lib, u in (('mg', 'Accès aux médecins généralistes (APL)', 'consultations par an et par habitant'), ('inf', 'Accès aux infirmiers (APL)', 'ETP pour 100 000 habitants'),
                        ('kine', 'Accès aux masseurs-kinésithérapeutes (APL)', 'ETP pour 100 000 habitants'), ('dent', 'Accès aux chirurgiens-dentistes (APL)', 'ETP pour 100 000 habitants'),
                        ('sf', 'Accès aux sages-femmes (APL)', 'ETP pour 100 000 femmes')):
        a = A.get(cle) or {}
        if a.get('valeurs'):
            cat.ajouter('apl_' + cle, 'sante', lib, u, -1, 'APL', a.get('annee'), a['valeurs'],
                        'Accessibilité potentielle localisée : offre de soins accessible en tenant compte de la distance et de la demande (âge de la population).', type_='niveau')
    bpe = J('BPE')
    equip = {}
    if bpe:
        for code, lib, th in EQUIPEMENTS:
            equip[code] = {'libelle': lib, 'theme': th, 'valeurs': {n: bpe.valeur(n, FACILITY_TYPE=code) or 0 for n in niv}}
        mg = {n: equip['D265']['valeurs'][n] for n in niv}
        cat.ajouter('medecins_10000', 'sante', 'Médecins généralistes pour 10 000 habitants', 'pour 10 000 hab.', -1, 'BPE', bpe.derniere(),
                    par_niveau(lambda n: _ratio(mg.get(n), pop.get(n), 10000)), 'Médecins généralistes recensés dans la base permanente des équipements, rapportés à la population.', mg, pop)

    # --- Accès aux droits et services : indicateurs de présence ---
    if bpe:
        fs = {n: equip['A128']['valeurs'][n] for n in niv}
        cat.ajouter('france_services', 'services', 'France services', 'structures', 0, 'BPE', bpe.derniere(), fs, 'Nombre de France services (accompagnement aux démarches administratives).', type_='nombre')
        cs = {n: equip['D506']['valeurs'][n] + equip['D508']['valeurs'][n] for n in niv}
        cat.ajouter('centres_sociaux', 'services', 'Centres sociaux et espaces de vie sociale', 'structures', 0, 'BPE', bpe.derniere(), cs, 'Équipements d’animation de la vie sociale agréés par la CAF.', type_='nombre')

    classes = [('Y_LT20', 'Moins de 20 ans'), ('Y20T64', '20-64 ans'), ('Y65T79', '65-79 ans'), ('Y_GE80', '80 ans ou plus')]
    ages = {'classes': classes, 'parts': {}, 'millesime': rp}
    for n in niv:
        vals = [val('POP', n, AGE=a, SEX='_T') for a, _ in classes]
        ages['parts'][n] = [None if v is None or not pop.get(n) else round(v / pop[n] * 100, 1) for v in vals]

    donnees = {
        'ages': ages,
        'version_kit': VERSION,
        'date_collecte': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
        'territoires': {k: ({kk: vv for kk, vv in v.items() if kk != 'communes'} if v else None) for k, v in t.items()},
        'nb_communes_epci': len(t['EPCI']['communes']) if t.get('EPCI') else None,
        'millesimes': {'rp': rp, 'rp_avant': rp_avant, 'filosofi': fm, 'caf': cd, 'bpe': bpe.derniere() if bpe else None,
                       'apl': (A.get('mg') or {}).get('annee'), 'petite_enfance': pe_an},
        'themes': THEMES,
        'indicateurs': cat.liste,
        'equipements': equip,
        'ips': R.get('IPS'),
        'qpv': R.get('QPV'),
        'zonage_sante': R.get('ZON'),
        'annuaire': R.get('ANN'),
        'sources': SOURCES,
        'erreurs': erreurs,
        'filosofi_france': 'France métropolitaine' if (J('FILO') and J('FILO').france_metro) else 'France',
    }
    donnees['sources'] = dict(SOURCES)
    donnees['themes'] = [list(x) for x in THEMES]
    ouvertes.enrichir(donnees, t, journal)
    return donnees
