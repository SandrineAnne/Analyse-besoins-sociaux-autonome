"""Production des livrables de l'ABS à partir des données (donnees.json) et de la rédaction (redaction.json).

Livrables : rapport complet (.docx), synthèse recto verso pour les élus (.docx), cahier de
concertation (.docx), données réutilisables (.xlsx, .csv, .json), page web autonome (.html),
présentation au conseil d'administration (.pptx), et PDF si LibreOffice est disponible.
"""
import csv
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import tempfile

from docx.shared import Cm, Pt

from . import marque, format as F
from . import graphiques as G
from . import docx_outils as W
from .analyse import LIBELLE_CLASSE
from .contenus import PARTENAIRES, QUESTIONS
from .completude import a_completer
from .ccas import LIGNES
from . import nd as ND
from . import documents as DOC
from . import maquette as M
from . import visuels as V
from . import clair as C
from . import cartes as K

FOND_CLASSE = {'fort': 'EBD9E4', 'modere': 'FCEBC4', 'favorable': 'E0EFE8', 'tres_favorable': 'BFDFCF'}
CLES = ['pop', 'taux_pauvrete', 'niveau_vie_median', 'chomage', 'rsa', 'familles_mono', 'seuls_80plus', 'apl_mg', 'part_y_ge65', 'menages_seuls', 'sans_diplome', 'proprietaires', 'trajet_voiture']


def nom_fichier(s):
    s = re.sub(r"[’'`]", ' ', s)
    s = re.sub(r'[^\w\- .]', ' ', s, flags=re.UNICODE)
    return re.sub(r'\s+', ' ', s).strip()


def _ind(d, i):
    return next((x for x in d['indicateurs'] if x['id'] == i), None)


def chiffres_cles(d, n=8):
    out = []
    for i in CLES:
        ind = _ind(d, i)
        if not ind or ind['valeurs'].get('COM') is None or ind.get('effectif_faible') or len(out) == n:
            continue
        v = ind['valeurs']
        comp = ('%s : %s' % (d['territoires']['DEP']['nom'], F.valeur(ind, v['DEP'], court=True))) if v.get('DEP') is not None else ''
        lib = C.COURT.get(i, ind['libelle'])
        if i == 'pop':
            ev = _ind(d, 'evol_pop')
            comp = ('%s par an depuis %s' % (F.valeur(ev, ev['valeurs']['COM'], court=True), ev['millesime'][:4])) if ev and ev['valeurs'].get('COM') is not None else ''
            lib = 'habitants (recensement %s)' % ind['millesime']
        if i == 'apl_mg':
            comp = '%s : %s' % (d['territoires']['DEP']['nom'], C.valeur(ind, v['DEP']))
        out.append((C.valeur(ind, v['COM']), lib, comp))
    return out[:n]


def lignes_tableau(d, theme, avec_epci=True):
    out = []
    for ind in [i for i in d['indicateurs'] if i['theme'] == theme]:
        v = ind['valeurs']
        if v.get('COM') is None and v.get('DEP') is None:
            continue
        cl = ind.get('classe')
        l = [ind['libelle'] + ('' if ind['unite'] in ('%',) else ' (' + ind['unite'] + ')'),
             {'t': F.valeur(ind, v.get('COM'), unite=False), 'gras': True}]
        if avec_epci:
            l.append(F.valeur(ind, v.get('EPCI'), unite=False))
        l += [F.valeur(ind, v.get('DEP'), unite=False), F.valeur(ind, v.get('FR'), unite=False),
              {'t': ('Effectif faible' if ind.get('effectif_faible') else LIBELLE_CLASSE.get(cl, '')) if ind['sens'] else 'Contexte',
               'fond': FOND_CLASSE.get(cl), 'italique': not ind['sens']}]
        out.append(l)
    return out


def notes_theme(d, code):
    """Raisons des « n.d. » du tableau d'un thème (mêmes lignes que lignes_tableau)."""
    out = ND.notes(d, [i for i in d['indicateurs'] if i['theme'] == code and not (i['valeurs'].get('COM') is None and i['valeurs'].get('DEP') is None)])
    if code == 'revenus' and ND.phrase_non_publies(d):
        out.append(ND.phrase_non_publies(d))
    return out


def _notes_nd(doc, d, code):
    l = notes_theme(d, code)
    if not l:
        return
    q = doc.add_paragraph()
    rr = q.add_run('Pourquoi « n.d. » (non disponible) ?')
    rr.bold, rr.font.size = True, Pt(9)
    q.paragraph_format.space_before, q.paragraph_format.space_after, q.paragraph_format.keep_with_next = Pt(4), Pt(1), True
    for x in l:
        W.puce(doc, x, taille=8.5)


def _entete(nom):
    """Nom de la commune en tête de colonne, ou « Commune » s'il devait être coupé."""
    return 'Commune' if len(nom) > 20 or max(len(m) for m in re.split(r'[\s-]', nom)) > 9 else nom


def _entetes(d, avec_epci=True):
    t = d['territoires']
    e = ['Indicateur', _entete(t['COM']['nom'])]
    if avec_epci:
        e.append('Interco.')
    return e + [t['DEP']['nom'], 'France', 'Lecture']


# ---------------------------------------------------------------- rapport, synthèse, concertation (maquette : documents.py)
def _carte_generale(chemin):
    import glob
    c = glob.glob(os.path.join(glob.escape(os.path.dirname(chemin)), '* - carte.png'))
    return c[0] if c else None


def _annexes(doc, d, r):
    t = d['territoires']
    com = t['COM']['nom']
    epci = bool(t.get('EPCI'))
    M.nouvelle_page(doc)
    doc.add_heading('Annexe B. Équipements et services de proximité', 1)
    eq = d.get('equipements') or {}
    if eq:
        lignes = [[e['libelle'], {'t': F.nombre(e['valeurs'].get('COM')), 'gras': True}] + ([F.nombre(e['valeurs'].get('EPCI'))] if epci else []) +
                  [F.nombre(e['valeurs'].get('DEP'))] for e in eq.values()]
        W.tableau(doc, ['Équipement', _entete(com)] + (['Interco.'] if epci else []) + [t['DEP']['nom']], lignes, accent=M.BLEU,
                  largeurs=[9, 2.5, 2.5, 2.5] if epci else [10, 3, 3], aligns=[None, 'droite', 'droite', 'droite'], taille=8.5)
        M.para(doc, 'Source : Insee, base permanente des équipements %s.' % (d['millesimes'].get('bpe') or ''), 9, couleur=M.GRIS)
    M.nouvelle_page(doc)
    doc.add_heading('Annexe C. Cadre légal et méthode', 1)
    s1, s2 = d.get('analyse', {}).get('seuils', {}).get('relatif', (10, 25))
    M.puces(doc, [
        'Chaque centre communal ou intercommunal d’action sociale produit une analyse des besoins sociaux de toute la population de son territoire (code de l’action sociale et des familles, article R. 123-1).',
        'L’analyse est un diagnostic sociodémographique fondé sur les données d’observation sociale du territoire, établi avec les partenaires publics et privés de l’action sociale.',
        'Le rapport est présenté au conseil d’administration au cours de l’année civile qui suit le renouvellement général des conseils municipaux : pour le mandat ouvert en mars 2026, au plus tard le 31 décembre 2027. Des analyses complémentaires, notamment thématiques, peuvent ensuite être présentées chaque année lors du débat d’orientation budgétaire.',
        'Un CCAS est obligatoire dans toute commune de 1 500 habitants et plus (article L. 123-4).',
        'Chaque indicateur est calculé de la même façon pour %s, %s, le département (%s) et la France.' % (com, 'son intercommunalité (%s)' % t['EPCI']['nom'] if epci else 'l’intercommunalité', t['DEP']['nom']),
        'La colonne « Lecture » compare la commune au département, dans le sens du besoin : « écart marqué » au-delà de %d %% d’écart relatif, « écart modéré » entre %d et %d %%. Pour les évolutions, l’écart se lit en points.' % (s2, s1, s2),
        '« n.d. » signifie « non disponible ». Ce n’est ni un zéro ni un oubli : la raison est donnée sous chaque tableau.'], 10)
    if d.get('erreurs'):
        M.para(doc, 'Sources indisponibles lors de la collecte : %s. Les indicateurs correspondants manquent.' % ', '.join(sorted(d['erreurs'])), 10, italique=True)
    m = d['millesimes']
    doc.add_heading('Sources et millésimes', 2)
    W.tableau(doc, ['Source', 'Millésime'], [
        ['Insee, recensement de la population', m.get('rp') or ''], ['Insee, Filosofi (revenus et pauvreté)', m.get('filosofi') or ''],
        ['CNAF, allocataires et prestations', m.get('caf') or ''], ['CNAF, accueil du jeune enfant', str(m.get('petite_enfance') or '')],
        ['DREES, accès aux professionnels de santé (APL)', m.get('apl') or ''], ['Insee, équipements (BPE)', m.get('bpe') or ''],
        ['France Travail et DARES, demandeurs d’emploi', m.get('dares') or ''], ['FINESS, établissements', m.get('finess') or ''], ['Annuaire Santé, professionnels', m.get('rpps') or ''],
        ['LOVAC, logements privés vacants', m.get('lovac') or ''], ['Insee, trajets domicile-travail', m.get('nav') or ''], ['Précarité énergétique (Ecolab)', m.get('precarite') or ''],
        ['DGFiP, comptes du CCAS', m.get('ccas') or '']], largeurs=[12, 5], accent=M.BLEU, taille=9)
    M.espace(doc, 8)
    M.puces(doc, ['%s — %s — %s' % (s['nom'], s['url'], s['licence']) for s in d['sources'].values()], 8.5, 1)
    M.nouvelle_page(doc)
    doc.add_heading('Annexe D. Définitions des indicateurs', 1)
    lignes = [[i['libelle'], i['definition'], '%s, %s' % (d['sources'][i['source']]['nom'], i['millesime'])] for i in d['indicateurs']]
    W.tableau(doc, ['Indicateur', 'Définition', 'Source'], lignes, largeurs=[4.5, 8, 4.5], taille=8, accent=M.BLEU)
    M.nouvelle_page(doc)
    h = doc.add_heading('Annexe E. Ce qu’il reste à compléter', 1)
    M.signet(h, 'completer')
    _completer_tableau(doc, r.get('_completer') or [])
    M.nouvelle_page(doc)
    doc.add_heading('Annexe F. Projet de délibération du conseil d’administration', 1)
    for l in [
        'Le conseil municipal,' if (r.get('auteur') or '').startswith('Commune') else 'Le conseil d’administration du %s,' % (r.get('auteur') or 'CCAS'),
        'Vu le code de l’action sociale et des familles, notamment ses articles L. 123-5 et R. 123-1 ;',
        'Vu le rapport d’analyse des besoins sociaux présenté en séance ;',
        'Après en avoir délibéré,',
        'PREND ACTE de la présentation du rapport d’analyse des besoins sociaux %s ;' % F.de_(com),
        'DÉCIDE de retenir comme orientations de travail les enjeux suivants : [à compléter] ;',
        'DEMANDE que des analyses complémentaires thématiques soient présentées lors des prochains débats d’orientation budgétaire.']:
        M.para(doc, l, 10.5, apres=8)


def _outils():
    return {'cles': chiffres_cles, 'lignes': lignes_tableau, 'entetes': _entetes, 'notes_nd': _notes_nd, 'complements': _complements,
            'appui': _appui_docx, 'annexes': _annexes, 'activite': _activite_tableau, 'carte_generale': _carte_generale}


def _euros(v):
    return 'aucun montant' if not v else F.nombre(v) + '\xa0€'


def _comptes_ccas(d):
    c = d.get('ccas') or {}
    cp = c.get('comptes')
    if not cp:
        return []
    ans = sorted(cp['exercices'])
    der = ans[-1]
    l = []
    for cle, lib, prec in LIGNES:
        if any(cp['exercices'][a].get(cle) for a in ans):
            l.append('%s (%s) : %s' % (lib, prec, ' ; '.join('%s en %s' % (_euros(cp['exercices'][a].get(cle)), a) for a in ans)))
    if not l:
        l = ['Aucune dépense enregistrée de %s à %s : l’aide passe peut-être par le budget de la commune.' % (ans[0], der)]
    if cp.get('annexes'):
        l.append('Services gérés dans un budget à part : %s.' % ', '.join(cp['annexes']))
    l.append('Montants du budget principal du CCAS. Certaines dépenses, comme le personnel, peuvent être portées par la commune : à confirmer avec le service financier.')
    return [('Le CCAS dans les comptes publics (DGFiP, exercices %s à %s)' % (ans[0], der) if len(ans) > 1 else 'Le CCAS dans les comptes publics (DGFiP, exercice %s)' % der, l)]


def _complements(d, code):
    out = []
    if code == 'enfance' and d.get('ips'):
        ip = d['ips']
        for cle, nom_, ref_ in (('ecoles', 'écoles', 'reference'), ('colleges', 'collèges', 'reference_colleges')):
            l = ['%s (%s) : IPS %s' % (e['nom'], e['secteur'], F.nombre(e['ips'], 1)) for e in ip.get(cle, []) if e.get('ips') is not None]
            if l:
                ref = ip.get(ref_) or {}
                rep_ = ' ; département : %s, France : %s' % (F.nombre(ref.get('DEP'), 1), F.nombre(ref.get('FR'), 1)) if ref.get('DEP') is not None else ''
                out.append(('Indice de position sociale des %s (rentrée %s%s)' % (nom_, (ip.get('rentree') or {}).get(cle) or '', rep_), l))
    if code in ('logement', 'revenus') and d.get('qpv'):
        if code == 'revenus':
            out.append(('Quartiers prioritaires de la politique de la ville (2024)', ['%s (%s)' % (q['nom'], q['code']) for q in d['qpv']]))
    if code == 'logement' and len(d.get('precarite_annees') or {}) > 1:
        out.append(('Précarité énergétique : à lire avec prudence',
                    [' ; '.join('%s : %s ménages (%s\xa0%%)' % (a, F.nombre(v[0]), F.nombre(v[1], 1)) for a, v in sorted(d['precarite_annees'].items())) + '.',
                     'L’indicateur est en cours de revue par son producteur. L’écart entre deux années peut tenir à la méthode : ne pas en déduire une évolution. À confronter aux demandes d’aide pour l’énergie.']))
    if code == 'services':
        out += _comptes_ccas(d)
        ann = d.get('annuaire') or {}
        if ann.get('ccas'):
            out.append(('CCAS ou CIAS recensé dans l’annuaire Service-public', ['%s%s' % (c['nom'], ' · SIRET ' + c['siret'] if c.get('siret') else '') for c in ann['ccas']]))
        eq = d.get('equipements') or {}
        pres = [e['libelle'] for e in eq.values() if e['theme'] in ('services',) and (e['valeurs'].get('COM') or 0) > 0]
        abs_ = [e['libelle'] for e in eq.values() if e['theme'] in ('services',) and not (e['valeurs'].get('COM') or 0) and (e['valeurs'].get('EPCI') or 0) > 0]
        if pres:
            out.append(('Présents dans la commune', pres))
        if abs_:
            out.append(('Absents de la commune mais présents dans l’intercommunalité', abs_))
    if code == 'sante' and (d.get('zonage_sante') or {}).get('professions'):
        z = d['zonage_sante']
        out.append(('Zonages de l’ARS (catégorie de la commune · part des habitants du département dans la catégorie la plus déficitaire · date de l’arrêté)',
                    ['%s : %s · %s\xa0%% · %s' % (p['profession'], p['libelle'].split(' (')[0], p['part_dep_penurie_max'], p['date_arrete'] or 'date non renseignée')
                     for p in z['professions']]))
        out.append(('Lecture', ['L’APL (tableau ci-dessus) est un repère : la moyenne du département est tirée par les pôles urbains. Le besoin se lit dans le zonage de l’ARS, '
                                'qui classe chaque commune pour chaque profession ; une commune « cumule les pénuries » quand elle est dans la catégorie la plus déficitaire '
                                'pour au moins trois professions qui ne manquent pas partout dans le département.']))
    q = d.get('quartiers') or {}
    if code == 'revenus':
        for cle, titre in (('qpv', 'Quartiers prioritaires de la politique de la ville : allocataires de la CAF'), ('iris', 'Quartiers de la commune (IRIS) : allocataires de la CAF')):
            z = (q.get(cle) or {}).get('zones') or []
            z = [x for x in z if x['allocataires']]  # quartiers sans allocataire (gare, parc, zone d'activité) : rien à lire
            if z:
                out.append(('%s (%s)' % (titre, q[cle]['date']),
                            ['%s : %s allocataires ; très bas revenus (quotient familial < 400 €) : %s ; RSA : %s'
                             % (x['nom'], F.nombre(x['allocataires']),
                                F.nombre(x['part_bas_revenus'], 1) + '\xa0%' if x['part_bas_revenus'] is not None else 'n.d.',
                                F.nombre(x['part_rsa'], 1) + '\xa0%' if x['part_rsa'] is not None else 'n.d.') for x in z]
                            + (['n.d. : moins de 20 allocataires, ou détail absent du fichier de la CAF.'] if any(x['part_bas_revenus'] is None or x['part_rsa'] is None for x in z) else [])))
    THEME_ISD = {'pa': 'age', 'ph': 'handicap', 'as': 'enfance', 'fa': 'enfance', 'ms': 'revenus', 'co': 'insertion', 'lg': 'logement'}
    rep = [x for x in (d.get('isd') or []) if THEME_ISD.get(x['id'][:2]) == code]
    if rep:
        out.append(('Repères départementaux (DREES, indicateurs sociaux départementaux)',
                    ['%s : %s dans le département%s (%s)' % (x['libelle'], F.nombre(x['DEP'], 1) + ('\xa0%' if x['unite'] == '%' else ''),
                                                             (', ' + F.nombre(x['FR'], 1) + ('\xa0%' if x['unite'] == '%' else '') + ' en France') if x['FR'] is not None else '',
                                                             x['annee']) for x in rep]))
    if code == 'age' and d.get('ehpad_prix'):
        com = d['territoires']['COM']['code']
        out.append(('Prix d’hébergement des EHPAD de l’intercommunalité (CNSA, chambre seule, par jour)',
                    ['%s%s : %s%s' % (e['nom'].title() if e['nom'].isupper() else e['nom'], '' if e['commune'] == com else ' (autre commune)',
                                      (F.nombre(e['prix'], 2) + '\xa0€') if e['prix'] else 'n.d.', ', habilité à l’aide sociale' if e['aide_sociale'] else '')
                     for e in d['ehpad_prix']] + (['n.d. : prix absent du fichier de la CNSA.'] if any(not e['prix'] for e in d['ehpad_prix']) else [])))
    fin = [e for e in (d.get('finess_commune') or []) if e['theme'] == code]
    if fin:
        pharma = [e for e in fin if e['code_cat'] in ('620', '627')]
        autres = sorted({'%s (%s)' % (e['nom'].title() if e['nom'].isupper() else e['nom'], e['categorie']) for e in fin if e not in pharma})
        if pharma:
            autres.append('%d pharmacie%s' % (len(pharma), 's' if len(pharma) > 1 else ''))
        out.append(('Établissements et services implantés dans la commune (FINESS)', autres[:25] + (['… et %d autres' % (len(autres) - 25)] if len(autres) > 25 else [])))
    ne = (d.get('finess_epci') or {}).get(code)
    if ne and d['territoires'].get('EPCI'):
        out.append(('Dans le reste de l’intercommunalité', ['%d établissement%s ou service%s de même nature (FINESS)' % (ne, 's' if ne > 1 else '', 's' if ne > 1 else '')]))
    if code == 'services' and d.get('inclusion_commune'):
        from .ouvertes import THEMES_INCLUSION
        par = {}
        for s in d['inclusion_commune']:
            for th in s['themes'] or ['autre']:
                par.setdefault(THEMES_INCLUSION.get(th, th.replace('-', ' ')), set()).add(s['structure'] or s['service'])
        out.append(('Offre d’insertion et d’accès aux droits recensée dans la commune (data·inclusion)',
                    ['%s : %s' % (k[0].upper() + k[1:], ', '.join(sorted(v)[:6]) + (' …' if len(v) > 6 else '')) for k, v in sorted(par.items(), key=lambda kv: -len(kv[1]))][:10]))
    if code in ('age', 'enfance', 'sante'):
        eq = d.get('equipements') or {}
        l = ['%s : %s dans la commune, %s dans l’intercommunalité' % (e['libelle'], F.nombre(e['valeurs'].get('COM')), F.nombre(e['valeurs'].get('EPCI')))
             for e in eq.values() if e['theme'] == code and ((e['valeurs'].get('COM') or 0) or (e['valeurs'].get('EPCI') or 0))]
        if l:
            out.append(('Équipements et services recensés (BPE %s)' % (d['millesimes'].get('bpe') or ''), l))
    return out


def _appui_docx(doc, d, ap, court=False):
    t = d['territoires']
    if ap.get('actions_commune'):
        q = doc.add_paragraph()
        q.add_run('Dans la commune').bold = True
        for a in ap['actions_commune'][: 4 if court else 20]:
            W.puce(doc, a['titre'] + (' : ' + a['detail'] if a.get('detail') and not court else ''), taille=9.5 if court else None)
    if ap.get('actions_epci'):
        q = doc.add_paragraph()
        q.add_run('Dans l’intercommunalité (%s)' % ((t.get('EPCI') or {}).get('nom') or '')).bold = True
        for a in ap['actions_epci'][: 4 if court else 20]:
            W.puce(doc, a['titre'] + (' : ' + a['detail'] if a.get('detail') and not court else ''), taille=9.5 if court else None)
    if ap.get('actions_departement') and not court:
        q = doc.add_paragraph()
        q.add_run('Partout dans le département').bold = True
        for a in ap['actions_departement'][:6]:
            W.puce(doc, a['titre'] + (' : ' + a['detail'] if a.get('detail') else ''), taille=9.5)
        if len(ap['actions_departement']) > 6:
            doc.add_paragraph('… et %d autres actions départementales (liste dans le fichier de données).' % (len(ap['actions_departement']) - 6))
    if ap.get('note_actions') and not court:
        q = doc.add_paragraph()
        q.add_run(ap['note_actions']).italic = True
    if ap.get('accompagnement'):
        q = doc.add_paragraph()
        q.add_run(ap.get('titre_accompagnement') or 'Ce que %s vous propose' % (ap.get('offre') or ap.get('organisme') or 'l’organisme d’appui')).bold = True
        for a in ap['accompagnement']:
            W.puce(doc, a, taille=9.5 if court else None)
    if ap.get('contact'):
        q = doc.add_paragraph()
        rr = q.add_run(ap['contact'])
        rr.italic = True


def _completer_tableau(doc, items):
    if not items:
        return
    doc.add_paragraph('En gras : indispensable pour que l’ABS soit conforme et présentable au conseil d’administration.').runs[0].italic = True
    W.tableau(doc, ['', 'À faire', 'Qui', 'Pourquoi'],
              [[{'t': '☐', 'gras': True}, {'t': x['quoi'], 'gras': x['priorite'] == 1}, x['qui'], x['pourquoi']] for x in items],
              largeurs=[0.8, 8.2, 3.2, 4.8], taille=8.5)


A_SAISIR = ['Demandes d’aide reçues (nombre)', 'Aides accordées (nombre)', 'Premier motif de demande (énergie, loyer, alimentation…)', 'Ménages aidés (nombre)',
            'Aide alimentaire (bénéficiaires)', 'Élections de domicile (nombre)', 'Dossiers instruits ou transmis (RSA, APA, aide sociale…)', 'Personnes inscrites au registre canicule']


def _activite_tableau(doc, d):
    """Tableau d'activité sur trois ans : montants publics déjà remplis, nombres à saisir par le CCAS."""
    cp = (d.get('ccas') or {}).get('comptes') or {}
    ex = cp.get('exercices') or {}
    der = cp.get('dernier_exercice') or int(d['date_collecte'][:4]) - 1
    ans = [str(der - 2), str(der - 1), str(der)]
    M.titre_page(doc, 'crayon', 'À compléter', 'L’activité du CCAS sur trois ans')
    doc.add_paragraph(('Les montants viennent des comptes publics (DGFiP). ' if ex else 'Aucun compte publié n’a été trouvé pour ce CCAS. ') +
                      'Les cases vides sont à remplir par le CCAS, en nombres agrégés : aucune situation individuelle, et aucun effectif inférieur à 5 dans un document diffusé.')
    lignes = [[{'t': lib + ' (€)', 'gras': True}] + [('0' if not ex[a].get(cle) else F.nombre(ex[a][cle])) if a in ex else '' for a in ans] for cle, lib, _ in LIGNES] if ex else []
    W.tableau(doc, ['Activité'] + ans, lignes + [[s, '', '', ''] for s in A_SAISIR], largeurs=[9.2, 2.6, 2.6, 2.6], aligns=[None, 'droite', 'droite', 'droite'], taille=10.5, accent=M.BLEU)
    if ex:
        q = doc.add_paragraph()
        rr = q.add_run('Montants du budget principal du CCAS, arrondis à l’euro. Aides : comptes 65133, 65134 et 65138. Relations publiques, fêtes et réceptions : compte 623, où figurent souvent le repas et les colis des aînés. '
                       'Un « 0 » signifie que rien n’est inscrit au budget du CCAS : la dépense peut être portée par la commune.')
        rr.italic, rr.font.size = True, Pt(8.5)


# ---------------------------------------------------------------- données
def donnees_xlsx(d, r, chemin):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    t = d['territoires']
    wb = Workbook()
    ws = wb.active
    ws.title = 'Indicateurs'
    ent = ['Thème', 'Indicateur', 'Unité', t['COM']['nom'], 'Intercommunalité', t['DEP']['nom'], 'France', 'Écart au département (%)', 'Lecture',
           'Numérateur commune', 'Dénominateur commune', 'Source', 'Millésime', 'Définition', 'Pourquoi « n.d. »', 'Identifiant']
    ws.append(ent)
    noms = dict(d['themes'])
    for ind in d['indicateurs']:
        v = ind['valeurs']
        x = [('n.d.' if v.get(n) is None and (n != 'EPCI' or t.get('EPCI')) else v.get(n)) for n in ('COM', 'EPCI', 'DEP', 'FR')]
        ws.append([noms[ind['theme']], ind['libelle'], ind['unite']] + x + [ind.get('ecart_dep'),
                   LIBELLE_CLASSE.get(ind.get('classe'), '') if ind['sens'] else 'Contexte', ind['numerateur'].get('COM'), ind['denominateur'].get('COM'),
                   d['sources'][ind['source']]['nom'], ind['millesime'], ind['definition'], ND.cellule(d, ind), ind['id']])
    if ND.phrase_non_publies(d):
        ws.append([])
        ws.append(['', ND.phrase_non_publies(d)])
    ws2 = wb.create_sheet('Équipements')
    ws2.append(['Code BPE', 'Équipement', 'Thème', t['COM']['nom'], 'Intercommunalité', t['DEP']['nom'], 'France'])
    for code, e in (d.get('equipements') or {}).items():
        ws2.append([code, e['libelle'], noms.get(e['theme'], e['theme'])] + [e['valeurs'].get(n) for n in ('COM', 'EPCI', 'DEP', 'FR')])
    ws3 = wb.create_sheet('Établissements scolaires')
    ws3.append(['Type', 'Établissement', 'Secteur', 'IPS', 'Effectifs', 'Rentrée'])
    ip = d.get('ips') or {}
    for typ in ('ecoles', 'colleges'):
        for e in ip.get(typ, []):
            ws3.append(['École' if typ == 'ecoles' else 'Collège', e['nom'], e['secteur'], e['ips'], e.get('effectifs'), (ip.get('rentree') or {}).get(typ)])
    cp = (d.get('ccas') or {}).get('comptes')
    if cp:
        wsc = wb.create_sheet('Comptes du CCAS')
        ans = sorted(cp['exercices'])
        wsc.append(['Ligne', 'Précision'] + ['%s (€)' % a for a in ans])
        for cle, lib, prec in LIGNES:
            wsc.append([lib, prec] + [cp['exercices'][a].get(cle) for a in ans])
        for row in wsc.iter_rows(min_row=2, min_col=3):
            for c in row:
                c.number_format = '#,##0'
        wsc.append([])
        wsc.append(['Source', 'DGFiP, balances comptables des établissements publics locaux ; budget principal du CCAS (SIREN %s)' % (d['ccas'].get('siren') or '')])
    ws4 = wb.create_sheet('Sources')
    ws4.append(['Code', 'Source', 'Adresse', 'Licence'])
    for k, s in d['sources'].items():
        ws4.append([k, s['nom'], s['url'], s['licence']])
    ws4.append([])
    ws4.append(['Millésimes'] + ['%s : %s' % (k, v) for k, v in d['millesimes'].items()])
    ws4.append(['Collecte', d['date_collecte']])
    for w in wb.worksheets:
        for c in w[1]:
            c.font = Font(bold=True, color='FFFFFF')
            c.fill = PatternFill('solid', fgColor=W.ACCENT)
            c.alignment = Alignment(wrap_text=True, vertical='center')
        w.freeze_panes = 'A2'
        w.auto_filter.ref = w.dimensions
        for i, col in enumerate(w.columns, 1):
            lg = max(len(str(c.value or '')) for c in col)
            w.column_dimensions[get_column_letter(i)].width = min(max(10, lg * 0.9), 60)
    for row in ws.iter_rows(min_row=2):
        for c in row[3:8]:
            if isinstance(c.value, float):
                c.number_format = '#,##0.0'
    wb.save(chemin)
    return chemin


def donnees_csv_json(d, r, chemin_csv, chemin_json):
    noms = dict(d['themes'])
    with open(chemin_csv, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['code_commune', 'commune', 'id', 'theme', 'indicateur', 'unite', 'valeur_commune', 'valeur_epci', 'valeur_departement', 'valeur_france',
                    'ecart_departement', 'lecture', 'source', 'millesime', 'explication_valeur_absente'])
        for ind in d['indicateurs']:
            v = ind['valeurs']
            w.writerow([d['territoires']['COM']['code'], d['territoires']['COM']['nom'], ind['id'], noms[ind['theme']], ind['libelle'], ind['unite'],
                        v.get('COM'), v.get('EPCI'), v.get('DEP'), v.get('FR'), ind.get('ecart_dep'),
                        LIBELLE_CLASSE.get(ind.get('classe'), '') if ind['sens'] else 'Contexte', ind['source'], ind['millesime'], ND.cellule(d, ind)])
    with open(chemin_json, 'w', encoding='utf-8') as f:
        json.dump({'donnees': d, 'redaction': {k: v for k, v in r.items() if not k.startswith('_')},
                   'a_completer': r.get('_completer'), 'appui': r.get('_appui')}, f, ensure_ascii=False, indent=1)
    return chemin_csv, chemin_json


# ---------------------------------------------------------------- page web autonome
def _tuiles_html(it):
    e = html.escape
    return '<div class="tuiles">%s</div>' % ''.join('<div class="tuile"><b>%s%s</b><span>%s</span><small>%s</small></div>' % (
        e(t[0]), ' <i style="color:#%s" aria-hidden="true">%s</i>' % (t[4], t[3]) if len(t) > 3 and t[3] else '', e(t[1]), e(t[2])) for t in it)


def _statut_html(d, code):
    lib, coul, forme = C.STATUTS[C.statut(d, code)]
    return '<span class="statut"><i style="color:#%s" aria-hidden="true">%s</i> %s</span>' % (coul, forme, html.escape(lib))


def _unique(svg_, prefixe):
    """Rend uniques les identifiants internes d'un dessin inséré plusieurs fois dans la même page."""
    for i in ('nd', 'cadre'):
        svg_ = svg_.replace('id="%s"' % i, 'id="%s_%s"' % (prefixe, i)).replace('url(#%s)' % i, 'url(#%s_%s)' % (prefixe, i))
    return svg_


def page_html(d, r, chemin):
    import base64
    t = d['territoires']
    com = t['COM']['nom']
    e = html.escape
    epci = bool(t.get('EPCI'))
    ul = lambda l, cl='': '<ul%s>%s</ul>' % (' class="%s"' % cl if cl else '', ''.join('<li>%s</li>' % e(x) for x in l))
    codes = DOC.themes(d)
    msg = lambda c: (r.get('themes') or {}).get(c, {}).get('message') or C.titre(d, c)
    nav = ''.join('<a href="#%s">%s%s</a>' % (c, V.icone_svg(c, 22), e(C.NOMS[c])) for c in codes)
    vue = ''.join('<a class="carte-th" href="#%s">%s<span><b>%s</b><em>%s</em>%s</span></a>' % (c, V.icone_svg(c, 40), e(C.NOMS[c]), e(msg(c)), _statut_html(d, c)) for c in codes)
    sections = []
    for c in codes:
        lig = lignes_tableau(d, c, epci)
        ent_ = _entetes(d, epci)
        rows = ''
        for li in lig:
            cells = []
            for k, x in enumerate(li):
                cls = ' class="n"' if 0 < k < len(li) - 1 else ''
                if isinstance(x, dict):
                    cells.append('<td%s%s>%s%s%s</td>' % (cls, ' style="background:#%s"' % x['fond'] if x.get('fond') else '', '<b>' if x.get('gras') else '', e(x['t']), '</b>' if x.get('gras') else ''))
                else:
                    cells.append('<td%s>%s</td>' % (cls, e(x)))
            rows += '<tr>%s</tr>' % ''.join(cells)
        tete = ''.join('<th%s>%s</th>' % (' class="n"' if 0 < k < len(ent_) - 1 else '', e(h)) for k, h in enumerate(ent_))
        ln = notes_theme(d, c)
        note_nd = '<p class="petit"><b>Pourquoi « n.d. » (non disponible) ?</b></p>' + ul(ln, 'petit') if ln else ''
        extra = ''.join('<p class="petit"><b>%s</b></p>%s' % (e(ti), ul(lst, 'petit')) for ti, lst in _complements(d, c))
        g, k = V.visuel_theme(d, c), K.carte_theme(d, c, auteur=DOC.auteur_carte(r))
        qs = (r.get('questions') or {}).get(c) or []
        sections.append('<section id="%s"><header>%s<div><p class="sur">%s %s</p><h2>%s</h2></div></header>%s<div class="duo"><figure>%s</figure><figure>%s</figure></div><h3>En clair</h3>%s%s'
                        '<details><summary>Tous les chiffres du thème</summary><div class="tab"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>%s%s</details></section>'
                        % (c, V.icone_svg(c, 52), e(C.NOMS[c]), _statut_html(d, c), e(msg(c)), _tuiles_html(DOC.tuiles_theme(d, c)),
                           (g or '') + ('<figcaption class="petit">n.d. = non disponible. %s</figcaption>' % e(' '.join(DOC.notes_graphe(d, c))) if DOC.notes_graphe(d, c) else ''), _unique(k, c) if k else '',
                           ul((r.get('themes') or {}).get(c, {}).get('commentaire') or C.phrases(d, c)),
                           '<div class="debat">%s<div><b>Propositions à débattre avec les habitants et les partenaires</b>%s</div></div>' % (V.icone_svg('question', 34), ul(qs)) if qs else '', tete, rows, note_nd, extra))
    enjeux = ''.join('<div class="enjeu">%s<div><h3>%d. %s</h3>%s%s%s</div></div>' % (V.icone_svg(x['theme'], 40), k, e(x['titre']), ul(x.get('constats', [])[:2]),
                     '<p><b class="t">Proposition à débattre :</b> <i>%s</i></p>' % e(x['questions'][0]) if x.get('questions') else '', '<p><b class="t">Piste à discuter :</b> %s</p>' % e(x['piste']) if x.get('piste') else '')
                     for k, x in enumerate(r.get('enjeux', []), 1)) or '<p>%s</p>' % e(r.get('sans_enjeu') or '')
    ap = r.get('_appui') or {}
    appui_html = ''
    if ap:
        bl = ''
        for cle, titre in (('actions_commune', 'Dans la commune'), ('actions_epci', 'Dans l’intercommunalité'), ('actions_departement', 'Partout dans le département')):
            if ap.get(cle):
                li = '<ul>%s</ul>' % ''.join('<li>%s%s</li>' % (e(a['titre']), (' : ' + e(a['detail'])) if a.get('detail') else '') for a in ap[cle])
                bl += '<h3>%s</h3>%s' % (e(titre), li if cle != 'actions_departement' else '<details><summary>Voir les %d actions</summary>%s</details>' % (len(ap[cle]), li))
        if ap.get('accompagnement'):
            bl += '<h3>%s</h3>%s' % (e(ap.get('titre_accompagnement') or 'Votre accompagnement'), ul(ap['accompagnement']))
        if ap.get('contact'):
            bl += '<p class="petit"><i>%s</i></p>' % e(ap['contact'])
        appui_html = '<section id="appui"><header>%s<div><p class="sur">Construire ensemble</p><h2>L’appui de %s</h2></div></header>%s</section>' % (V.icone_svg('partenaires', 52), e(ap.get('offre') or ap.get('organisme') or ''), bl)
    lg = DOC.logo(r)
    logo_html = ''
    if lg:
        with open(lg, 'rb') as f:
            logo_html = '<img class="logo" alt="%s" src="data:image/png;base64,%s">' % (e(ap.get('organisme') or ''), base64.b64encode(f.read()).decode())
    comp = ''.join('<tr><td>%s%s%s</td><td>%s</td><td>%s</td></tr>' % ('<b>' if x['priorite'] == 1 else '', e(x['quoi']), '</b>' if x['priorite'] == 1 else '', e(x['qui']), e(x['pourquoi'])) for x in r.get('_completer') or [])
    rep = ''.join('<li><i style="color:#%s" aria-hidden="true">%s</i> %s</li>' % (coul, forme, e(lib)) for lib, coul, forme in C.STATUTS.values())
    vals = {'TITRE': e(r.get('titre') or 'ABS'), 'COM': e(com), 'NAV': nav, 'LOGO': logo_html, 'ILLUSTRATION': V.illustration(), 'TUILES': _tuiles_html(chiffres_cles(d)), 'CENT': V.cent_habitants(d) or '',
            'RESUME': ul(r.get('resume', [])), 'VUE': vue, 'ENJEUX': enjeux, 'SECTIONS': ''.join(sections), 'APPUI': appui_html, 'NAVAPPUI': '<a href="#appui">L’appui disponible</a>' if ap else '', 'COMPLETER': comp, 'REPERES': rep,
            'SOURCES': ''.join('<li>%s : <a href="%s">%s</a></li>' % (e(s['nom']), e(s['url']), e(s['url'])) for s in d['sources'].values()),
            'ICO_LOUPE': V.icone_svg('loupe', 52), 'ICO_CARTE': V.icone_svg('carte', 52), 'ICO_QUESTION': V.icone_svg('question', 52), 'ICO_CRAYON': V.icone_svg('crayon', 52),
            'STATUT': '<p class="jet">Version de travail : premier jet à relire et à compléter avec les partenaires.</p>' if str(r.get('statut', '')).startswith('premier jet') else '',
            'PIED': e('%s · données vérifiées le %s · %s' % (r.get('auteur') or '', '/'.join(reversed(d['date_collecte'][:10].split('-'))), r.get('mention') or 'page autonome'))}
    page = marque.remplacer(PAGE, marque.C)
    for k, v in vals.items():
        page = page.replace('@@%s@@' % k, v)
    with open(chemin, 'w', encoding='utf-8') as f:
        f.write(page)
    return chemin


PAGE = '''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>@@TITRE@@</title>
<style>
:root{--b:#0B2545;--t:#E39B00;--tf:#1F6F5C;--tx:#17202A;--g:#56616D;--l:#D9DDE2}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font:16px/1.55 Arial,Helvetica,sans-serif;color:var(--tx);background:#fff}
a{color:var(--b)}a:focus-visible,summary:focus-visible{outline:3px solid var(--t);outline-offset:2px}
.app{display:grid;grid-template-columns:264px minmax(0,1fr)}
aside{border-right:3px solid var(--t);padding:20px 16px;position:sticky;top:0;height:100vh;overflow:auto}
aside .logo{width:150px;display:block;margin-bottom:18px}aside h1{font-size:22px;color:var(--b);margin:0;line-height:1.15}aside p{color:var(--g);font-size:13px;margin:4px 0 12px}
nav a{display:flex;gap:10px;align-items:center;padding:6px 6px;color:var(--tx);text-decoration:none;font-size:14.500px;border-radius:6px}nav a:hover{background:#F4F6F8}
main{padding:28px 40px 60px;max-width:1120px}
.ouv svg{width:100%;height:auto;display:block}.ouv h2{font-size:40px;margin:0;color:var(--b);line-height:1.1}.ouv p.acc{font-size:20px;margin:6px 0 12px}.sur{color:var(--tf);font-weight:700;margin:0;font-size:14px}
section{padding:34px 0 8px;border-top:1px solid var(--l);margin-top:34px;scroll-margin-top:8px}
section>header{display:flex;gap:16px;align-items:center;border-bottom:2px solid var(--t);padding-bottom:12px;margin-bottom:18px}section>header svg{flex:none}
h2{font-size:25px;line-height:1.2;color:var(--b);margin:2px 0 0}h3{font-size:17px;color:var(--b);margin:20px 0 6px}
.statut{font-weight:700;color:var(--g);margin-left:14px;font-size:13.500px;white-space:nowrap}.statut i,.tuile i,.rep i{font-style:normal}
.tuiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:18px 14px;margin:14px 0 20px}.tuile{border-left:4px solid var(--t);padding:2px 0 2px 12px}
.tuile b{display:block;font-size:29px;line-height:1.15;color:var(--b)}.tuile b i{font-size:17px}.tuile span{display:block;font-weight:700;font-size:14px;line-height:1.3}.tuile small{color:var(--g);font-size:13px}
.vue{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:0 26px}.carte-th{display:flex;gap:14px;padding:14px 0;border-bottom:1px solid var(--l);text-decoration:none;color:var(--tx)}.carte-th svg{flex:none}
.carte-th b{display:block;color:var(--b);font-size:16.500px}.carte-th em{display:block;font-style:normal;font-size:14.500px}.carte-th .statut{margin:0}.carte-th:hover b{text-decoration:underline}
.duo{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:30px;align-items:start}figure{margin:0}figure svg{width:100%;height:auto;max-width:520px;display:block}.cent svg{max-width:none}
.debat,.enjeu{display:flex;gap:16px}.debat{border:1px solid var(--l);border-left:6px solid var(--t);padding:14px 18px;margin:18px 0}.debat svg,.enjeu svg{flex:none}.debat ul{margin:6px 0 0}
.enjeu{padding:16px 0;border-bottom:1px solid var(--l)}.enjeu h3{margin:0 0 4px}.enjeu p{margin:6px 0}.t{color:var(--tf)}ul{padding-left:20px;margin:6px 0}li{margin:3px 0}li::marker{color:var(--tf)}
details{margin:14px 0}summary{cursor:pointer;color:var(--b);font-weight:700}.tab{overflow-x:auto;margin-top:10px}table{border-collapse:collapse;width:100%;font-size:14px}th{background:var(--b);color:#fff;text-align:left;padding:7px 9px}td{border-bottom:1px solid var(--l);padding:7px 9px;vertical-align:top}.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.petit{font-size:14px}.jet{border-left:6px solid #C1121C;padding:8px 14px;margin:0 0 18px}.rep{list-style:none;padding:0;font-size:13.500px;margin:0}footer{color:var(--g);font-size:13px;margin-top:40px}
@media(max-width:900px){.app{grid-template-columns:minmax(0,1fr)}.duo{grid-template-columns:minmax(0,1fr)}.vue{grid-template-columns:minmax(0,1fr)}section{overflow-wrap:anywhere}nav a{min-width:0}table{display:block;overflow-x:auto}figure svg{max-width:100%}aside{position:static;height:auto;border-right:0;border-bottom:3px solid var(--t)}nav{display:grid;grid-template-columns:1fr 1fr}main{padding:20px 16px}.ouv h2{font-size:32px}.statut{margin-left:0;display:block}}
@media print{aside{display:none}.app{display:block}section{break-inside:avoid-page}}
</style></head><body><div class="app">
<aside>@@LOGO@@<h1>@@COM@@</h1><p>Analyse des besoins sociaux</p><nav aria-label="Sommaire"><a href="#essentiel">L’essentiel</a><a href="#enjeux">Les sujets à débattre</a>@@NAV@@@@NAVAPPUI@@<a href="#completer">À compléter</a><a href="#sources">Sources</a></nav>
<h3>Les repères</h3><ul class="rep">@@REPERES@@</ul><p>« n.d. » veut dire « non disponible » : la raison est donnée sous chaque tableau.</p></aside>
<main>@@STATUT@@<div class="ouv"><p class="sur">ANALYSE DES BESOINS SOCIAUX</p><h2>@@COM@@</h2><p class="acc">Comprendre les besoins, en parler, choisir ensemble</p>@@ILLUSTRATION@@</div>
<section id="essentiel"><header>@@ICO_LOUPE@@<div><p class="sur">L’essentiel</p><h2>@@COM@@ d’un coup d’œil</h2></div></header>@@TUILES@@<h3>Si @@COM@@ comptait 100 habitants</h3><figure class="cent">@@CENT@@</figure><h3>Ce qu’il faut retenir</h3>@@RESUME@@</section>
<section id="themes"><header>@@ICO_CARTE@@<div><p class="sur">L’essentiel</p><h2>Dix thèmes, une lecture rapide</h2></div></header><div class="vue">@@VUE@@</div></section>
<section id="enjeux"><header>@@ICO_QUESTION@@<div><p class="sur">L’essentiel</p><h2>Les sujets à mettre en débat</h2></div></header>@@ENJEUX@@</section>
@@SECTIONS@@@@APPUI@@
<section id="completer"><header>@@ICO_CRAYON@@<div><p class="sur">Et maintenant ?</p><h2>Ce qu’il reste à compléter</h2></div></header><p>En gras : indispensable avant la présentation au conseil d’administration.</p><div class="tab"><table><thead><tr><th>À faire</th><th>Qui</th><th>Pourquoi</th></tr></thead><tbody>@@COMPLETER@@</tbody></table></div></section>
<section id="sources"><h2>Sources et limites</h2><ul class="petit">@@SOURCES@@</ul><p class="petit">Un écart est un signal à examiner avec les partenaires, pas une conclusion. Données publiques regroupées : aucune donnée personnelle.</p></section>
<footer>@@PIED@@</footer></main></div></body></html>'''


# ---------------------------------------------------------------- présentation
def presentation_pptx(d, r, chemin, dossier_img, accent=W.ACCENT):
    """Diaporama du conseil d'administration : une idée par diapositive, titres qui énoncent le message."""
    from PIL import Image
    from pptx import Presentation
    from pptx.dml.color import RGBColor as PRGB
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Cm as PCm, Pt as PPt
    com = d['territoires']['COM']['nom']
    prs = Presentation()
    prs.slide_width, prs.slide_height = PCm(33.867), PCm(19.05)
    vide = prs.slide_layouts[5]
    c = PRGB.from_string
    AC, TQ, TF, GR, TX = c(M.BLEU), c(M.TURQ), c(M.TURQ_F), c(M.GRIS), c(M.TXT)
    lg = DOC.logo(r)

    def texte(s, x, y, w, h, contenu, taille=18, gras=False, couleur=TX, puces=False, centre=False, italique=False):
        tf = s.shapes.add_textbox(PCm(x), PCm(y), PCm(w), PCm(h)).text_frame
        tf.word_wrap = True
        for k, li in enumerate(contenu if isinstance(contenu, list) else [contenu]):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            if puces:
                q = p.add_run()
                q.text = '•  '
                q.font.size, q.font.bold, q.font.color.rgb, q.font.name = PPt(taille), True, TQ, 'Arial'
            u = p.add_run()
            u.text = li
            u.font.size, u.font.bold, u.font.italic, u.font.color.rgb, u.font.name = PPt(taille), gras, italique, couleur, 'Arial'
            p.space_after = PPt(7)
            if centre:
                p.alignment = PP_ALIGN.CENTER

    def trait(s, x, y, w, h, coul=TQ):
        t = s.shapes.add_shape(1, PCm(x), PCm(y), PCm(w), PCm(h))
        t.fill.solid()
        t.fill.fore_color.rgb = coul
        t.line.fill.background()
        t.shadow.inherit = False

    def image(s, f, x, y, w, h, alt='', droite=False):
        with Image.open(f) as im:
            a, b = im.size
        k = min(w / a, h / b)
        p = s.shapes.add_picture(f, PCm(x + (w - a * k if droite else 0)), PCm(y), PCm(a * k), PCm(b * k))
        p._element.nvPicPr.cNvPr.set('descr', alt)
        return a * k, b * k

    def diapo(titre, explication=None, icone=None, statut=None, notes=None):
        s = prs.slides.add_slide(vide)
        t = s.shapes.title
        t.left, t.top, t.width, t.height = PCm(3.5 if icone else 1.4), PCm(0.7), PCm(24.5 if lg else 28), PCm(1.7)
        tf = t.text_frame
        tf.word_wrap = True
        tf.text = titre
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        u = p.runs[0]
        u.font.size, u.font.bold, u.font.color.rgb, u.font.name = PPt(27 if len(titre) < 48 else 22), True, AC, 'Arial'
        if icone:
            image(s, V.icone_png(icone), 1.4, 0.75, 1.75, 1.75)
        if explication:
            texte(s, 3.5 if icone else 1.4, 2.35, 26, 0.9, explication, 13.5, couleur=GR)
        if statut:
            texte(s, 24.8, 3.6, 8.2, 0.8, '%s %s' % (statut[2], statut[0]), 14, True, c(statut[1] if statut[1] != '8A5A00' else '8A5A00'))
        if lg:
            image(s, lg, 29.0, 0.8, 3.6, 1.6, 'Logo', True)
        trait(s, 1.4, 3.4, 31.1, 0.06)
        texte(s, 1.4, 18.05, 28, 0.7, 'Analyse des besoins sociaux · %s · données publiques' % com, 9.5, couleur=GR)
        texte(s, 31, 18.05, 1.6, 0.7, str(len(prs.slides)), 9.5, True, GR)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        return s

    def tuiles(s, it, x, y, w, h=3.1, taille=27):
        pas = w / len(it)
        for k, t in enumerate(it):
            trait(s, x + k * pas, y, 0.09, h - .5)
            texte(s, x + k * pas + .15, y - .2, pas - .3, 1.3, t[0], taille, True, AC)
            if len(t) > 3 and t[3]:
                texte(s, x + k * pas + .15 + V.largeur_texte(t[0], taille, True) / 28.35 + .35, y + .15, 1.2, 1, t[3], 15, True, c(t[4]))
            texte(s, x + k * pas + .15, y + 1.15, pas - .3, 1.2, t[1], 12.5, True)
            texte(s, x + k * pas + .15, y + 2.25, pas - .3, .7, t[2], 11.5, couleur=GR)

    s = prs.slides.add_slide(vide)
    t = s.shapes.title
    t.left, t.top, t.width, t.height = PCm(2), PCm(2.4), PCm(24), PCm(2.6)
    t.text_frame.text = com
    p = t.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.runs[0].font.size, p.runs[0].font.bold, p.runs[0].font.color.rgb, p.runs[0].font.name = PPt(54 if len(com) < 18 else 40), True, AC, 'Arial'
    texte(s, 2, 1.4, 24, 1, 'ANALYSE DES BESOINS SOCIAUX', 16, True, TF)
    texte(s, 2, 5.0, 28, 1.2, 'Comprendre les besoins, en parler, choisir ensemble', 24)
    if lg:
        image(s, lg, 27.0, 1.4, 5.2, 2.2, 'Logo', True)
    image(s, V.png(V.illustration(), 2000), 2, 6.9, 29.8, 9.3, 'Dessin : un village et ses habitants')
    texte(s, 2, 16.6, 29, 1, '%s · Présentation au conseil d’administration%s' % (r.get('auteur') or '', ' · ' + r['mention'] if r.get('mention') else ''), 13, couleur=GR)

    s = diapo('%s d’un coup d’œil' % com, 'Chaque chiffre est comparé à la moyenne du département.', 'loupe', notes='Présenter trois ou quatre chiffres, pas tous. Demander : est-ce que cela correspond à ce que vous voyez ?')
    cc = chiffres_cles(d)
    for k in range(0, len(cc), 4):
        tuiles(s, cc[k:k + 4], 1.4, 4.6 + (k // 4) * 4.3, 31.1 * min(1, len(cc[k:k + 4]) / 4), 3.6, 34)
    texte(s, 1.4, 13.6, 31, 4, [x for x in r.get('resume', [])[:3]], 14, puces=True)
    h100 = V.cent_habitants(d)
    if h100:
        s = diapo('Si %s comptait 100 habitants' % com, 'Répartition par âge au recensement %s.' % (d['millesimes'].get('rp') or ''), 'demo', notes='Image à garder en tête pour la suite : chaque personnage représente un habitant sur cent.')
        image(s, V.png(h100, 2000), 1.4, 4.0, 31, 9.8, 'Répartition par âge de 100 habitants')
        ph = [q for q in (C.phrase(d, x) for x in [C.ind(d, i) for i in ('menages_seuls', 'familles_mono', 'sans_voiture', 'taux_pauvrete', 'trajet_voiture')] if C.solide(x)) if q][:3]
        texte(s, 1.4, 14.3, 31, 3.5, ph, 15, puces=True)
    s = diapo('Dix thèmes, une lecture rapide', 'Un repère signale un sujet à examiner ensemble : ce n’est pas un jugement.', 'carte', notes='Laisser les participants dire quels thèmes les surprennent.')
    for k, th in enumerate(DOC.themes(d)):
        x, y = 1.4 + (k // 5) * 15.9, 4.1 + (k % 5) * 2.75
        image(s, V.icone_png(th), x, y, 1.5, 1.5)
        lib, coul, forme = C.STATUTS[C.statut(d, th)]
        texte(s, x + 1.8, y - .25, 6.2, .9, C.NOMS[th], 16, True, AC)
        texte(s, x + 8.0, y - .2, 7.4, .9, '%s %s' % (forme, lib), 12.5, True, c(coul if coul != '8A5A00' else '8A5A00'))
        texte(s, x + 1.8, y + .6, 13.2, 1.3, (r.get('themes') or {}).get(th, {}).get('message') or C.titre(d, th), 13, couleur=TX)
    if not r.get('enjeux') and r.get('sans_enjeu'):
        s = diapo('Aucun écart net : les priorités viendront du terrain', 'Les données publiques ne distinguent pas la commune du département.', 'question')
        texte(s, 1.4, 4.4, 31, 4, r['sans_enjeu'], 18)
    for k, en in enumerate(r.get('enjeux', [])[:5], 1):
        th = en['theme']
        ln = DOC.notes_graphe(d, th)
        s = diapo('%d. %s' % (k, en['titre']), C.NOMS[th], th, C.STATUTS[C.statut(d, th)], notes='Propositions à débattre :\n- ' + '\n- '.join(en.get('questions', [])) + ('\nPiste à discuter : ' + en['piste'] if en.get('piste') else ''))
        it = DOC.tuiles_theme(d, th)
        tuiles(s, it, 1.4, 4.7, 21.0, 3.4, 26)
        g = V.visuel_theme(d, th)
        if g:
            image(s, V.png(g, 1300), 1.4, 8.4, 10.6, 9.2, 'Graphique')
        crt = DOC.carte(d, dict(r, _appui=dict(r.get('_appui') or {}, logo=None)), th, 1300, 420)
        if crt:
            image(s, crt, 22.9, 4.6, 9.7, 13.2, 'Carte', True)
        texte(s, 12.6, 8.3, 9.8, 1, 'Propositions à débattre', 17, True, TF)
        texte(s, 12.6, 9.4, 9.8, 6.5, en.get('questions', [])[:2], 14.5, puces=True)
        if ln:
            texte(s, 12.6, 15.6, 9.8, 2.2, ['n.d. = non disponible. ' + ln[0]] + ln[1:], 9.5, couleur=GR)
    pi = [e for e in r.get('enjeux', []) if e.get('piste')]
    if pi:
        s = diapo('Des pistes à discuter', 'Des idées pour lancer l’échange, jamais des conclusions.', 'piste')
        pas = min(2.75, 13.4 / len(pi))
        for k, en in enumerate(pi):
            y = 4.2 + k * pas
            image(s, V.icone_png(en['theme']), 1.4, y, 1.5, 1.5)
            texte(s, 3.3, y - .25, 29, .9, C.NOMS[en['theme']], 15, True, AC)
            texte(s, 3.3, y + .5, 29, 1.8, en['piste'], 13.5)
    ap = r.get('_appui')
    if ap and (ap.get('accompagnement') or ap.get('actions_commune') or ap.get('actions_epci')):
        s = diapo(ap.get('titre_diapo') or '%s vous accompagne' % (ap.get('offre') or ap.get('organisme')), 'Actions déjà présentes sur le territoire, et usage du kit.', 'partenaires')
        lig = [a['titre'] for a in (ap.get('actions_commune', []) + ap.get('actions_epci', []))[:5]]
        texte(s, 1.4, 4.1, 15, 1, 'Près de chez vous', 17, True, TF)
        texte(s, 1.4, 5.2, 15, 12, lig or ['%d actions du Département couvrent tout le territoire.' % len(ap.get('actions_departement', []))], 14, puces=True)
        texte(s, 17.4, 4.1, 15, 1, ap.get('titre_accompagnement') or 'Votre accompagnement', 17, True, TF)
        texte(s, 17.4, 5.2, 15, 12, ap.get('accompagnement', [])[:4], 14, puces=True)
    s = diapo('Et maintenant ?', 'Le rapport est présenté au conseil d’administration avant le 31 décembre 2027 (CASF, art. R. 123-1).', 'calendrier')
    image(s, V.png(V.frise(DOC.ETAPES_ABS), 2000), 1.4, 5.0, 31, 10, 'Calendrier en cinq étapes')
    s = diapo('Sources', 'Données publiques regroupées ; aucune donnée personnelle.', 'loupe')
    so = [x['nom'] for x in d['sources'].values()]
    m2 = (len(so) + 1) // 2
    texte(s, 1.4, 4.1, 15.2, 13.5, so[:m2], 10.5, puces=True)
    texte(s, 17.2, 4.1, 15.2, 13.5, so[m2:], 10.5, puces=True)
    prs.save(chemin)
    return chemin


def en_pdf(chemins, dossier):
    """Convertit les .docx en PDF avec LibreOffice, s'il est installé."""
    exe = shutil.which('soffice') or shutil.which('libreoffice')
    if not exe:
        return []
    with tempfile.TemporaryDirectory() as profil:
        try:
            subprocess.run([exe, '-env:UserInstallation=file://' + profil, '--headless', '--convert-to', 'pdf', '--outdir', dossier] + list(chemins),
                           check=True, capture_output=True, timeout=300)
        except Exception:
            return []
    return [os.path.join(dossier, os.path.splitext(os.path.basename(c))[0] + '.pdf') for c in chemins]


FORMATS = ('rapport', 'synthese', 'completer', 'concertation', 'xlsx', 'csv', 'html', 'pptx', 'pdf')


def completer(r):
    """Valeurs par défaut pour les rubriques laissées vides dans redaction.json."""
    r = dict(r)
    r['partenaires'] = r.get('partenaires') or PARTENAIRES
    q = dict(QUESTIONS)
    q.update({k: v for k, v in (r.get('questions') or {}).items() if v})
    r['questions'] = q
    return r


def produire(d, r, dossier, formats=FORMATS, accent=W.ACCENT, appui=None):
    r = completer(r)
    if appui is None and os.path.exists(os.path.join(dossier, 'appui.json')):
        with open(os.path.join(dossier, 'appui.json'), encoding='utf-8') as f:
            appui = json.load(f)
    if appui:
        r['_appui'] = appui
        if not r.get('mention') and appui.get('mention'):
            r['mention'] = appui['mention']
    r['_completer'] = a_completer(d, appui)
    os.makedirs(dossier, exist_ok=True)
    img = os.path.join(dossier, '.images')
    os.makedirs(img, exist_ok=True)
    base = nom_fichier('ABS %s' % d['territoires']['COM']['nom'])
    faits = []
    docx_pdf = []
    if 'rapport' in formats:
        faits.append(DOC.rapport(d, r, os.path.join(dossier, base + ' - rapport complet.docx'), _outils()))
        docx_pdf.append(faits[-1])
    if 'synthese' in formats:
        faits.append(DOC.synthese(d, r, os.path.join(dossier, base + ' - synthese elus.docx'), _outils()))
        docx_pdf.append(faits[-1])
    if 'completer' in formats:
        faits.append(DOC.completer(d, r, os.path.join(dossier, base + ' - a completer.docx'), _outils()))
    if 'concertation' in formats:
        faits.append(DOC.concertation(d, r, os.path.join(dossier, base + ' - cahier de concertation.docx'), _outils()))
        docx_pdf.append(faits[-1])
    if 'xlsx' in formats:
        faits.append(donnees_xlsx(d, r, os.path.join(dossier, base + ' - donnees.xlsx')))
    if 'csv' in formats:
        faits.extend(donnees_csv_json(d, r, os.path.join(dossier, base + ' - indicateurs.csv'), os.path.join(dossier, base + ' - donnees.json')))
    if 'html' in formats:
        faits.append(page_html(d, r, os.path.join(dossier, base + ' - page web.html')))
    if 'pptx' in formats:
        faits.append(presentation_pptx(d, r, os.path.join(dossier, base + ' - presentation CA.pptx'), img, accent))
    if 'pdf' in formats and docx_pdf:
        faits.extend(en_pdf(docx_pdf, dossier))
    elif 'pdf-synthese' in formats and 'synthese' in formats:
        faits.extend(en_pdf([c for c in docx_pdf if 'synthese' in c or 'concertation' in c], dossier))
    shutil.rmtree(img, ignore_errors=True)
    return [f for f in faits if f and os.path.exists(f)]
