"""Contrôle les paquets avant publication, et les compare à ceux de l'an dernier.

  python3 controler.py [--avant <dossier des paquets précédents>] [--rapport controle.md]
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

RACINE = os.path.abspath(os.environ.get('ABS_NATIONAL', 'donnees-nationales'))
FAUTES = re.compile(r'undefined|NaN|\bNone\b|cause inconnue| à le | de le | à les | de les |que en France')


def charger(d):
    out = {}
    for p in sorted(glob.glob(os.path.join(d, '*.json'))):
        with open(p, encoding='utf-8') as f:
            out[os.path.basename(p)[:-5]] = json.load(f)
    return out


def valeurs(P):
    ids = [m['id'] for m in P['meta']]
    return {(c, ids[k]): v[0] for c, f in P['com'].items() for k, v in enumerate(f['v']) if v}


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--paquets', default=os.path.join(RACINE, 'paquets'))
    a.add_argument('--avant')
    a.add_argument('--rapport', default='controle.md')
    a = a.parse_args()
    N, L, rouge = charger(a.paquets), [], 0
    if not N:
        sys.exit('Aucun paquet dans ' + a.paquets)
    nb = sum(len(P['com']) for P in N.values())
    vides, hors, textes, sans_raison, erreurs = collections.Counter(), [], [], [], collections.Counter()
    for d, P in N.items():
        ids, meta = [m['id'] for m in P['meta']], P['meta']
        for c, f in P['com'].items():
            for k, v in enumerate(f['v']):
                if not v:
                    continue
                if v[0] is None:
                    vides[ids[k]] += 1
                    if str(k) not in f['nd']:
                        sans_raison.append('%s %s : %s' % (c, f['n'], ids[k]))
                elif meta[k]['unite'].startswith('%') and meta[k]['type'] == 'taux' and not 0 <= v[0] <= 100:
                    hors.append('%s %s : %s = %s' % (c, f['n'], ids[k], v[0]))
            for e in f.get('er') or {}:
                erreurs[e] += 1
            s = json.dumps([f['re'], f['en'], [(t['t'], t['p'], t['nt']) for t in f['th'].values()]], ensure_ascii=False)
            m = FAUTES.search(s)
            if m:
                textes.append('%s %s : « %s »' % (c, f['n'], s[max(0, m.start() - 30):m.end() + 20]))
    L += ['# Contrôle des paquets', '', '- Départements : %d ; communes : %d ; données préparées le %s' % (len(N), nb, ', '.join(sorted({P['date'] for P in N.values()})))]
    for t, l, bloque in (('Valeur absente sans raison', sans_raison, 1), ('Part hors de 0 à 100 %', hors, 1), ('Texte à corriger', textes, 1)):
        L += ['- %s : **%d**' % (t, len(l))] + ['  - ' + x for x in l[:15]]
        rouge += bool(l) and bloque
    if erreurs:
        rouge += 1
        L += ['- Sources en erreur : ' + ', '.join('%s (%d communes)' % x for x in erreurs.most_common())]
    L += ['', '## Indicateurs les plus souvent absents', ''] + ['- %s : %d %% des communes' % (i, round(100 * n / nb)) for i, n in vides.most_common(12)]
    if a.avant:
        V = charger(a.avant)
        ia, ib = {m['id'] for P in V.values() for m in P['meta']}, {m['id'] for P in N.values() for m in P['meta']}
        L += ['', '## Par rapport à la version précédente', '', '- Indicateurs disparus : ' + (', '.join(sorted(ia - ib)) or 'aucun'), '- Indicateurs nouveaux : ' + (', '.join(sorted(ib - ia)) or 'aucun')]
        rouge += bool(ia - ib)
        E = collections.defaultdict(list)
        for d in sorted(set(N) & set(V)):
            x, y = valeurs(V[d]), valeurs(N[d])
            for k in x.keys() & y.keys():
                if x[k] is not None and y[k] is not None:
                    E[k[1]].append(abs(y[k] - x[k]) / max(abs(x[k]), 1e-9) if x[k] else 0)
        L += ['- Départements manquants : ' + (', '.join(sorted(set(V) - set(N))) or 'aucun'), '', '| Indicateur | Communes comparées | Valeurs changées | Évolution médiane |', '|---|---|---|---|']
        for i, l in sorted(E.items(), key=lambda z: -sorted(z[1])[len(z[1]) // 2]):
            l.sort()
            L.append('| %s | %d | %d %% | %.1f %% |' % (i, len(l), round(100 * sum(1 for z in l if z > 1e-6) / len(l)), 100 * l[len(l) // 2]))
    with open(a.rapport, 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('\n'.join(L[:14]))
    print('\nRapport complet : %s' % a.rapport)
    sys.exit('À corriger avant de publier.' if rouge else 0)


if __name__ == '__main__':
    main()
