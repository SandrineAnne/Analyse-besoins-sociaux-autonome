/* Chiffres ajoutés par la commune : lecture d'un tableau, petits effectifs, phrases, sujets à signaler. Aucune IA (RG-02). */
(function (A) {
  'use strict';
  const F = A.F, MIN = 5, COMPARER = 20;
  const lire = (x) => {
    if (typeof x === 'number') return Number.isFinite(x) ? x : null;
    const s = String(x ?? '').replace(/[\s\u202f\u00a0€]/g, '').replace(',', '.');
    return /^-?\d+(\.\d+)?$/.test(s) ? Number(s) : null;
  };
  /** RG-07 : un total de 1 à 4 personnes n'est jamais écrit tel quel dans un document. */
  function montrer(r, v) {
    if (v === null || v === undefined) return '—';
    if (r.personnes && v > 0 && v < MIN) return 'moins de 5';
    return F.nombre(v, 0) + (r.unite === '€' ? F.INS + '€' : '');
  }
  /** Première et dernière année renseignées. */
  function bornes(r) {
    const a = Object.keys(r.valeurs).filter((k) => r.valeurs[k] !== null && r.valeurs[k] !== undefined).sort();
    return a.length ? { a0: a[0], a1: a[a.length - 1], v0: r.valeurs[a[0]], v1: r.valeurs[a[a.length - 1]] } : null;
  }
  /** Variation en %, seulement si les deux effectifs suffisent (20 personnes, ou un montant non nul). */
  function variation(r) {
    const b = bornes(r);
    if (!b || b.a0 === b.a1 || !b.v0) return null;
    if (r.personnes && (b.v0 < COMPARER || b.v1 < COMPARER)) return null;
    return (b.v1 / b.v0 - 1) * 100;
  }
  const min = (s) => s.charAt(0).toLowerCase() + s.slice(1);
  /** Une à trois phrases factuelles pour une rubrique : dernier total, évolution, part du public concerné, repère public à rapprocher (RG-08). */
  function phrases(T, r) {
    const b = bornes(r);
    if (!b) return [];
    const out = [], v = variation(r);
    let s = r.libelle + ' : ' + montrer(r, b.v1) + ' en ' + b.a1;
    if (b.a0 !== b.a1) {
      s += v !== null ? ', soit ' + (Math.abs(v) < 0.5 ? 'un niveau stable' : (v > 0 ? '+' : '') + F.nombre(v, 0) + F.INS + '%') + ' depuis ' + b.a0 : ' (' + montrer(r, b.v0) + ' en ' + b.a0 + ')';
    }
    out.push(s + '.');
    const c = A.COUVERTURES[r.id], ic = c && T.ind(c[0]);
    if (ic && ic.num.COM && b.v1 >= MIN && ic.num.COM >= COMPARER) out.push('À rapporter à ' + F.nombre(ic.num.COM) + ' ' + c[1] + ' (' + ic.millesime + ').');
    const li = (r.lien || []).map((i) => T.ind(i)).filter((i) => i && i.valeurs.COM !== null && !i.faible).slice(0, 1);
    if (li.length) out.push('Repère public : ' + min(li[0].libelle) + ', ' + F.valeur(li[0], li[0].valeurs.COM, { court: true }) + ' (' + T.dep.nom + ' : ' + F.valeur(li[0], li[0].valeurs.DEP, { court: true }) + ').');
    return out;
  }
  /** Part des demandes qui aboutissent, si les deux totaux sont connus la même année. */
  function tauxAccord(rubs) {
    const d = rubs.find((r) => r.id === 'aides_demandees'), a = rubs.find((r) => r.id === 'aides_accordees');
    const an = d && a && Object.keys(d.valeurs).filter((k) => d.valeurs[k] >= COMPARER && a.valeurs[k] !== null && a.valeurs[k] !== undefined && a.valeurs[k] <= d.valeurs[k]).sort().pop();
    return an ? 'Sur 100 demandes d’aide reçues en ' + an + ', ' + F.nombre(a.valeurs[an] / d.valeurs[an] * 100) + ' ont été acceptées.' : null;
  }
  /** Sujets que les chiffres locaux signalent : hausse d'au moins 25 % sur des effectifs suffisants. Une proposition, jamais une conclusion (RG-05). */
  function signaux(rubs) {
    return rubs.map((r) => ({ r, v: variation(r) })).filter((x) => x.v !== null && x.v >= 25 && x.r.id !== 'aides_montant').sort((x, y) => y.v - x.v);
  }
  /** Lit le tableau « Activité » : une ligne par rubrique, une colonne par année. */
  function lireActivite(lignes) {
    const h = lignes.findIndex((l) => l.filter((c) => /^20\d{2}$/.test(String(c ?? '').trim())).length >= 1);
    if (h < 0) return { rubriques: [], alertes: ['Aucune colonne d’année (2024, 2025…) n’a été trouvée.'] };
    const ans = lignes[h].map((c, k) => [k, String(c ?? '').trim()]).filter(([, a]) => /^20\d{2}$/.test(a));
    const col = (re, d) => { const k = lignes[h].findIndex((c) => re.test(String(c ?? ''))); return k < 0 ? d : k; };
    const cl = col(/rubrique|libell|indicateur|intitul/i, 0), cu = col(/unit/i, -1), ct = col(/th[èe]me/i, -1);
    const parCle = Object.fromEntries(A.RUBRIQUES.map((r) => [A.D.cle(r.libelle), r])), themes = Object.fromEntries(A.D.P.themes.flatMap(([c, n, l]) => [[A.D.cle(n), c], [A.D.cle(l), c], [c, c]]));
    const rubriques = [], alertes = [];
    lignes.slice(h + 1).forEach((l, i) => {
      const lib = String(l[cl] ?? '').trim();
      if (!lib || /^exemple/i.test(lib)) return;
      const valeurs = {};
      for (const [k, a] of ans) {
        const brut = l[k];
        if (brut === null || brut === undefined || String(brut).trim() === '') continue;
        const v = lire(brut);
        if (v === null || v < 0) alertes.push('Ligne ' + (h + i + 2) + ', ' + a + ' : « ' + String(brut).slice(0, 20) + ' » n’est pas un nombre, la case est ignorée.');
        else valeurs[a] = v;
      }
      if (!Object.keys(valeurs).length) return;
      const r = parCle[A.D.cle(lib)], th = ct >= 0 ? themes[A.D.cle(l[ct])] : null, u = cu >= 0 ? String(l[cu] ?? '').trim() : '';
      if (!r && !th) alertes.push('« ' + lib.slice(0, 60) + ' » : thème non reconnu, la ligne est rangée dans « Droits et services ».');
      rubriques.push(r ? { ...r, valeurs } : { id: 'libre_' + A.D.cle(lib).replace(/ /g, '_').slice(0, 40), libre: true, theme: th || 'services', libelle: lib.slice(0, 120), unite: u.slice(0, 30), personnes: !/€|euro|passage|appel|repas|heure/i.test(u), lien: [], valeurs });
    });
    return { rubriques, alertes };
  }
  /** Lit une liste simple dont les colonnes sont reconnues par leur titre. */
  function lireListe(lignes, colonnes) {
    const h = lignes.findIndex((l) => colonnes.filter(([, re, req]) => !req || l.some((c) => re.test(String(c ?? '')))).length === colonnes.length);
    if (h < 0) return null;
    const pos = colonnes.map(([n, re]) => [n, lignes[h].findIndex((c) => re.test(String(c ?? '')))]);
    return lignes.slice(h + 1).map((l) => Object.fromEntries(pos.map(([n, k]) => [n, k < 0 ? '' : typeof l[k] === 'number' ? l[k] : String(l[k] ?? '').trim()]))).filter((o) => Object.values(o).some((x) => x !== '') && !/^exemple/i.test(String(Object.values(o)[0])));
  }
  A.LOCAL = { montrer, bornes, variation, phrases, tauxAccord, signaux, lireActivite, lireListe, lire, MIN };
})(globalThis.ABS = globalThis.ABS || {});
