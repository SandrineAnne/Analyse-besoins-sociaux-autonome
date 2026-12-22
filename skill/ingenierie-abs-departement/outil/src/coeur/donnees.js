/* RG-04 : une valeur absente arrive toujours avec sa raison (raison). */
/* Lecture du paquet de données d'un département : une fiche simple par commune ou intercommunalité. */
(function (A) {
  'use strict';
  let P = null;
  function charger(paquet) {
    if (!paquet || paquet.format !== 1) throw new Error('Données illisibles : le fichier de l’outil est incomplet. Téléchargez-le à nouveau.');
    P = paquet;
    if (P.dep.ref) for (const o of [A.STATUTS, A.CLASSES]) for (const k in o) { const s = (x) => x.replace('du département', 'de la moyenne nationale'); o[k] = Array.isArray(o[k]) ? [s(o[k][0]), ...o[k].slice(1)] : s(o[k]); }
    return P;
  }
  const cle = (s) => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/œ/g, 'oe').replace(/[^a-z0-9]+/g, ' ').replace(/\bst\b/g, 'saint').replace(/\bste\b/g, 'sainte').trim();
  function liste() {
    const c = Object.entries(P.com).map(([code, f]) => ({ code, nom: f.n, type: 'commune', hab: hab(f), po: f.po || [] }));
    const i = Object.entries(P.int).map(([code, f]) => ({ code, nom: f.n, type: 'intercommunalité', hab: hab(f) }));
    return c.concat(i).map((x) => ({ ...x, cle: cle(x.nom) })).sort((a, b) => a.cle.localeCompare(b.cle));
  }
  /** Recherche par nom, par code postal (partagé entre communes) ou par code Insee (propre à chacune). Renvoie aussi le code reconnu. */
  function trouver(l, q) {
    const n = String(q).replace(/\s/g, '').toUpperCase();
    if (/^(\d{2,5}|2[AB]\d{0,3})$/.test(n)) {
      const a = l.filter((x) => (x.po || []).some((p) => p.startsWith(n))).map((x) => ({ ...x, par: 'postal' }));
      return a.concat(n.length === 5 ? l.filter((x) => x.code === n && !a.some((y) => y.code === n)).map((x) => ({ ...x, par: 'insee' })) : []);
    }
    const c = cle(q); return c ? l.filter((x) => x.cle.startsWith(c)).concat(l.filter((x) => !x.cle.startsWith(c) && x.cle.includes(c))) : [];
  }
  /** « 44390 », « 45000 et 45100 », ou « 75001 et 20 autres ». */
  const postaux = (po) => (!po || !po.length ? '' : po.length < 3 ? po.join(' et ') : po[0] + ' et ' + (po.length - 1) + ' autres');
  const rang = (id) => P.meta.findIndex((m) => m.id === id);
  const hab = (f) => { const v = f.v[rang('pop')]; return v ? v[0] : null; };
  function territoire(code) {
    const interco = code.length === 9, f = (interco ? P.int : P.com)[code];
    if (!f) return null;
    const ep = f.e ? P.epci[f.e] : null;
    const inds = [];
    f.v.forEach((v, k) => {
      if (!v) return;
      const m = P.meta[k], e = ep ? ep.v[k] || [null, null, null] : null;
      const millesime = (f.m && f.m[k]) || m.millesime;
      const sens = f.m && f.m.s && f.m.s[k] !== undefined ? f.m.s[k] : m.sens;
      inds.push({ ...m, k, sens, millesime, definition: (f.m && f.m.d && f.m.d[k]) || m.definition, valeurs: { COM: v[0], EPCI: e ? e[0] : null, DEP: m.dep[0], FR: m.fr[0] },
        num: { COM: v[1], EPCI: e ? e[1] : null, DEP: m.dep[1], FR: m.fr[1] }, den: { COM: v[2], EPCI: e ? e[2] : null, DEP: m.dep[2], FR: m.fr[2] }, classe: v[3], faible: !!v[4], raison: (f.nd && f.nd[k]) || '' });
    });
    const par = Object.fromEntries(inds.map((i) => [i.id, i]));
    return { code, nom: f.n, interco, po: f.po || [], f, epci: ep ? { code: f.e, nom: ep.nom, eq: ep.eq } : null, dep: { ...P.dep, nom: P.dep.ref || P.dep.nom }, sansDep: !!P.dep.ref, inds, ind: (id) => par[id] || null, membres: interco ? f.mb : f.e ? Object.keys(P.com).filter((c) => P.com[c].e === f.e) : [code],
      equipements: P.eqm.map(([id, libelle, theme, dep], k) => ({ id, libelle, theme, COM: f.eq[k], EPCI: ep ? ep.eq[k] : null, DEP: dep })),
      themes: P.themes.map(([c, nom, long]) => ({ code: c, nom, long, ...f.th[c] })) };
  }
  /** Repère de comparaison : le département, ou la France pour Paris (commune et département à la fois). */
  const rep = (dep, fr) => (P.dep.ref ? fr : dep);
  A.D = { rep, charger, liste, trouver, postaux, territoire, cle, get P() { return P; } };
  A.STATUTS = {
    fort: ['Écart à examiner', '#7A1F5C', '▲'], surveiller: ['Point à surveiller', '#8A5A00', '◆'], peu: ['Trop peu de cas pour conclure', '#5B6470', '○'],
    proche: ['Proche du département', '#5B6470', '●'], favorable: ['Plutôt favorable', '#1F6F5C', '✓'],
  };
  A.CLASSES = { fort: 'Écart marqué', modere: 'Écart modéré', proche: 'Proche du département', favorable: 'Plus favorable', tres_favorable: 'Nettement plus favorable', repere: 'Repère (voir zonage ARS)' };
})(globalThis.ABS = globalThis.ABS || {});
