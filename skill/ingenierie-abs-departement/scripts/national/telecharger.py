"""Télécharge les données publiques de toute la France dans le dossier ABS_NATIONAL (environ 1 Go, dix minutes).

  export ABS_NATIONAL=/chemin/abs-2027     (un dossier vide par année)
  python3 telecharger.py                   (relancer : il reprend ce qui manque)
"""
import concurrent.futures as cf
import json
import os
import sys
import threading
import time
import urllib.parse
import urllib.request
import zipfile

RACINE = os.path.abspath(os.environ.get('ABS_NATIONAL', 'donnees-nationales'))
B, PQ = os.path.join(RACINE, 'brut'), os.path.join(RACINE, 'pq')
UA = {'User-Agent': 'abs-ingenierie/1.0 (donnees publiques)', 'Accept-Encoding': 'identity'}
INSEE = ('DS_RP_POPULATION_PRINC DS_RP_MENAGES_PRINC DS_RP_MENAGES_COMP DS_RP_FAMILLE_COMP DS_RP_LOGEMENT_PRINC DS_RP_LOGEMENT_COMP DS_RP_EMPLOI_LR_PRINC '
         'DS_RP_DIPLOMES_PRINC DS_FILOSOFI_CC DS_POPULATIONS_REFERENCE DS_ETAT_CIVIL_NAIS_COMMUNES DS_ETAT_CIVIL_DECES_COMMUNES DS_BPE DS_RP_NAVETTES_PRINC').split()
CAF, DARES, EDUC = 'https://data.caf.fr', 'https://data.dares.travail-emploi.gouv.fr', 'https://data.education.gouv.fr'
ECO, JB = 'https://data.economie.gouv.fr', 'balances-comptables-des-etablissements-publics-locaux-depuis-2010'
GEO = 'https://geo.api.gouv.fr/'
CATALOGUE = '/api/explore/v2.1/catalog/datasets/'


def lire_json(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120) as r:
        return json.loads(r.read())


def ecrire(nom, o):
    with open(os.path.join(B, nom), 'w', encoding='utf-8') as f:
        json.dump(o, f, ensure_ascii=False)


def prendre(url, nom, essais=4, delai=900):
    c, err = os.path.join(B, nom), ''
    if os.path.exists(c) and os.path.getsize(c) > 50:
        return nom, 'déjà là'
    for n in range(essais):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=delai) as r, open(c + '.part', 'wb') as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            os.replace(c + '.part', c)
            return nom, '%.1f Mo' % (os.path.getsize(c) / 1e6)
        except Exception as e:  # le réseau peut échouer de mille façons : on réessaie, puis on le dit
            err = str(e)
            time.sleep(2 * (n + 1))
    return nom, 'ÉCHEC ' + err


def par_morceaux(url, nom, pas=8 << 20):
    """Gros fichiers Insee : le serveur coupe les longs transferts ; on lit par plages et on contrôle la taille annoncée."""
    c = os.path.join(B, nom)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=dict(UA, Range='bytes=0-10')), timeout=60) as r:
            total = int(r.headers['Content-Range'].split('/')[1])
    except Exception as e:
        return nom, 'ÉCHEC %s' % e
    if os.path.exists(c) and os.path.getsize(c) == total:
        return nom, 'déjà là'
    with open(c + '.part', 'wb') as f:
        pos = 0
        while pos < total:
            for n in range(6):
                try:
                    q = urllib.request.Request(url, headers=dict(UA, Range='bytes=%d-%d' % (pos, min(pos + pas, total) - 1)))
                    with urllib.request.urlopen(q, timeout=90) as r:
                        b = r.read()
                    if len(b) != min(pas, total - pos):
                        raise IOError('morceau incomplet')
                    break
                except Exception as e:
                    err = e
                    time.sleep(2 * (n + 1))
            else:
                return nom, 'ÉCHEC %s' % err
            f.write(b)
            pos += len(b)
    os.replace(c + '.part', c)
    return nom, '%.1f Mo' % (total / 1e6)


def ods(base, jeu, **p):
    return base + CATALOGUE + jeu + '/exports/csv?' + urllib.parse.urlencode(dict(p, delimiter=';'))


def requete(base, jeu, **p):
    return lire_json(base + CATALOGUE + jeu + '/records?' + urllib.parse.urlencode(p))['results']


def liste():
    """[(adresse, fichier)] ; les dates les plus récentes sont demandées à chaque producteur."""
    L, vus = [], set()
    for x in lire_json('https://api.insee.fr/melodi/catalog/all'):
        if x.get('identifier') in INSEE:
            for p in x['product']:
                if p['format'] == 'CSV' and p['id'].endswith('CSV_FR'):
                    L.append((p['accessURL'], 'insee_%s.zip' % x['identifier']))
                    vus.add(x['identifier'])
    if set(INSEE) - vus:
        sys.exit('Jeux Insee introuvables au catalogue (renommés ?) : ' + ', '.join(sorted(set(INSEE) - vus)))
    dates = sorted(str(r['dtreffre'])[:10] for r in requete(CAF, 's_ben_com_f', select='dtreffre', group_by='dtreffre', limit=50) if r.get('dtreffre'))
    der = dates[-1]
    av = next((x for x in dates if x.startswith(str(int(der[:4]) - 4))), dates[0])
    ecrire('caf_dates.json', {'der': der, 'avant': av, 'dates': dates})
    w = lambda x: "dtreffre=date'%s'" % x
    L += [(ods(CAF, 's_ben_com_f', where=w(der), select='numcomdo,indfoy_ndur,indnbp_ndur,indfoy_rsa,indfoy_ppa,indfoy_ndural'), 'caf_ben.csv'),
          (ods(CAF, 's_ben_com_f', where=w(av), select='numcomdo,indfoy_ndur,indfoy_rsa'), 'caf_ben_avant.csv'),
          (ods(CAF, 'ndur_s_qf_400_com_f', where=w(der) + ' and qf_400="Moins de 400 euros"', select='numcomdo,indfoy_ndur'), 'caf_qf400.csv'),
          (ods(CAF, 's_sitfam_com_f', where=w(der) + ' and sitfam in ("Seul avec enfant à charge","Seul sans enfant à charge")', select='numcomdo,sitfam,indfoy_ndur'), 'caf_sitfam.csv'),
          (ods(CAF, 's_age_10_com_f', where=w(der) + ' and age_10="60 ans ou plus"', select='numcomdo,indfoy_ndur'), 'caf_age60.csv')]
    for n in ('com', 'epci', 'dep', 'nat'):
        L += [(ods(CAF, 'txcouv_pe_' + n), 'caf_pe_%s.csv' % n), (ods(CAF, 'txcouv_pl_' + n), 'caf_pl_%s.csv' % n)]
    for z, ci, cn in (('iris', 'numirisd', 'nomiris'), ('qpv', 'numqp24', 'nomqpv')):
        L += [(ods(CAF, 's_ben_%s_f' % z, select='dtreffre,numcomdo,%s,%s,indfoy_ndur,indfoy_rsa,indfoy_ppa,indfoy_ndural,indfoy_asf' % (ci, cn), where=w(der)), 'caf_ben_%s.csv' % z),
              (ods(CAF, 'ndur_s_qf_400_%s_f' % z, select='numcomdo,%s,qf_400,indfoy_ndur' % ci, where=w(der)), 'caf_qf_%s.csv' % z)]
    dd = requete(DARES, 'dares_defm_communales-brutes', select='date', where='categorie="ABC"', order_by='date desc', limit=1)[0]['date']
    da = '%d-%s' % (int(dd[:4]) - 4, dd[5:])
    ecrire('dares_dates.json', [dd, da])
    L.append((ods(DARES, 'dares_defm_communales-brutes', where='categorie="ABC" and sexe="Total" and date in ("%s","%s")' % (dd, da)), 'dares.csv'))
    L += [(ods(EDUC, 'fr-en-ips-ecoles-ap2022'), 'ips_ecoles.csv'), (ods(EDUC, 'fr-en-ips-colleges-ap2023'), 'ips_colleges.csv')]
    L.append((ods('https://opendata.caissedesdepots.fr', 'quartiers-prioritaires-de-la-politique-de-la-ville-au-1er-janvier-2024'), 'qpv.csv'))
    L.append(('https://api-lannuaire.service-public.gouv.fr' + CATALOGUE + 'api-lannuaire-administration/exports/json?' + urllib.parse.urlencode(
        {'where': '(pivot LIKE "ccas" OR pivot LIKE "cias" OR pivot LIKE "maison_france_service" OR pivot LIKE "france_services")', 'select': 'nom,code_insee_commune,pivot,siret'}), 'annuaire.json'))
    m = int(str(requete(ECO, JB, select='max(exer) as m', limit=1)[0]['m'])[:4])
    ecrire('balances_der.json', m)
    for a in range(m - 2, m + 1):
        L.append((ods(ECO, JB, where='ctype=431 and year(exer)=%d' % a, select='siren,ident,exer,lbudg,nomen,compte,sd,sc'), 'balances_%d.csv' % a))
    L.append((ods(ECO, JB, where='year(exer)>=%d and ctype>431 and ctype<470 and siren like "26*"' % (m - 2), select='siren,lbudg,ctype,count(*) as n', group_by='siren,lbudg,ctype'), 'balances_annexes.csv'))
    L += [(GEO + 'communes?fields=code,nom,codesPostaux,population,surface,centre,codeEpci,codeDepartement,codeRegion', 'geo_communes.json'),
          (GEO + 'epcis?fields=code,nom,codesDepartements,population', 'geo_epcis.json'), (GEO + 'departements?fields=code,nom,codeRegion', 'geo_departements.json'),
          (GEO + 'communes_associees_deleguees?fields=code,nom,chefLieu,type', 'geo_deleguees.json'),
          ('https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/values_agg?field=etiquette_dpe&size=0', 'dpe_france.json')]
    an = str(requete('https://data.ameli.fr', 'demographie-effectifs-et-les-densites', select='max(annee) as a', limit=1)[0]['a'])[:4]
    ecrire('ameli_an.json', an)
    L.append(('https://data.ameli.fr' + CATALOGUE + 'demographie-effectifs-et-les-densites/exports/json?' + urllib.parse.urlencode(
        {'where': 'annee=date\'%s\' AND profession_sante="Ensemble des médecins généralistes" AND libelle_sexe="tout sexe"' % an}), 'ameli.json'))
    return L


_verrou, _dernier = threading.Lock(), [0.0]


def lentement(u):
    """Recherche d'entreprises : sept appels par seconde au plus."""
    for n in range(8):
        with _verrou:
            a = .16 - (time.time() - _dernier[0])
            if a > 0:
                time.sleep(a)
            _dernier[0] = time.time()
        try:
            return lire_json(u)
        except Exception as e:
            err = e
            time.sleep(2 * (n + 1))
    raise err


def sirene(d):
    nom, out = 'dep/sirene_%s.json' % d, []
    if os.path.exists(os.path.join(B, nom)):
        return nom, 'déjà là'
    try:
        for nj in ('7361', '7367'):  # CCAS, CIAS
            p = 1
            while True:
                r = lentement('https://recherche-entreprises.api.gouv.fr/search?' + urllib.parse.urlencode({'departement': d, 'nature_juridique': nj, 'per_page': 25, 'page': p}))
                out += [{'nj': nj, 'nom': x['nom_complet'], 'siren': x['siren'], 'creation': x.get('date_creation'), 'etat': x.get('etat_administratif'),
                         'commune': x['siege'].get('commune'), 'epci': x['siege'].get('epci')} for x in r['results']]
                if p >= r.get('total_pages', 1):
                    break
                p += 1
    except Exception as e:
        return nom, 'ÉCHEC %s' % e
    ecrire(nom, out)
    return nom, '%d CCAS et CIAS' % len(out)


def convertir():
    """Fichiers Insee (zip de CSV) -> parquet, pour que les calculs prennent des secondes."""
    import duckdb
    os.makedirs(PQ, exist_ok=True)
    for j in INSEE:
        z, p = os.path.join(B, 'insee_%s.zip' % j), os.path.join(PQ, j + '.parquet')
        if os.path.exists(p) and os.path.getmtime(p) >= os.path.getmtime(z):
            continue
        with zipfile.ZipFile(z) as f:
            n = next(x for x in f.namelist() if x.endswith('_data.csv'))
            t = f.extract(n, PQ)
        duckdb.sql("copy (select * from read_csv('%s', delim=';', header=true, all_varchar=true, quote='\"')) to '%s' (format parquet, compression zstd)" % (t, p))
        os.remove(t)
        print(j, 'converti', flush=True)


def main():
    os.makedirs(os.path.join(B, 'dep'), exist_ok=True)
    rates = 0
    with cf.ThreadPoolExecutor(6) as ex:
        for n, e in ex.map(lambda x: (par_morceaux if x[1].startswith('insee_') else prendre)(*x), liste()):
            rates += 'ÉCHEC' in e
            print(n, e, flush=True)
    with open(os.path.join(B, 'geo_departements.json'), encoding='utf-8') as f:
        deps = [d['code'] for d in json.load(f) if len(d['code']) == 2 or d['code'].startswith('97')]
    with cf.ThreadPoolExecutor(8) as ex:
        F = [ex.submit(sirene, d) for d in deps]
        F += [ex.submit(prendre, 'https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/values_agg?field=code_insee_ban;etiquette_dpe&agg_size=1000;10&size=0&code_insee_ban_starts=' + d, 'dep/dpe2_%s.json' % d) for d in deps]
        F += [ex.submit(prendre, GEO + 'departements/%s/communes?fields=nom,code,codeEpci,population&format=geojson&geometry=contour' % d, 'dep/contour_%s.json' % d) for d in deps]
        for f in cf.as_completed(F):
            n, e = f.result()
            if 'ÉCHEC' in e:
                rates += 1
                print(n, e, flush=True)
    if rates:
        sys.exit('%d fichier(s) en échec : relancer la même commande, elle reprend ce qui manque.' % rates)
    convertir()
    print('Terminé. Étape suivante : preparer.py')


if __name__ == '__main__':
    main()
