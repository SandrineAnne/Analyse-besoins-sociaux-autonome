/* Mise en forme française des nombres : mêmes règles que la skill (format.py), pour des documents identiques. */
(function (A) {
  'use strict';
  const ESP = '\u202f', INS = '\u00a0';
  /** Arrondi « au pair » en cas d'égalité exacte, comme Python, pour retrouver les mêmes chiffres. */
  function fixe(v, d) {
    const demi = [2, 4, 8][d];
    if (demi && Number.isInteger(v * demi) && !Number.isInteger(v * demi / 2)) {
      const p = 10 ** d, x = v * p, b = Math.floor(x);
      if (x - b === 0.5) return ((b % 2 === 0 ? b : b + 1) / p).toFixed(d);
    }
    return v.toFixed(d);
  }
  function nombre(v, d = 0) {
    if (v === null || v === undefined || Number.isNaN(v)) return 'n.d.';
    const [e, f] = fixe(Math.abs(v), d).split('.');
    return (v < 0 && Number(fixe(Math.abs(v), d)) !== 0 ? '-' : '') + e.replace(/\B(?=(\d{3})+$)/g, ESP) + (f ? ',' + f : '');
  }
  function decimales(m) {
    if (m.note === 'arrondi' || m.type === 'nombre' || m.unite.startsWith('€')) return 0;
    if (m.id.startsWith('apl_')) return m.id === 'apl_mg' ? 2 : 0;
    return 1;
  }
  function uniteCourte(m) {
    const u = m.unite;
    if (u.startsWith('%')) return '%';
    if (u.startsWith('€')) return '€';
    return /^(pour 1(00|0? 000) |pour 10 000 |pour 1 000 |ETP pour|consultations)/.test(u) ? '' : u;
  }
  /** « 26,0 % », « 21 740 € », « 9,3 »… */
  function valeur(m, v, { unite = true, court = false } = {}) {
    if (v === null || v === undefined) return 'n.d.';
    const d = decimales(m);
    if (Math.abs(v) < 0.5 * 10 ** -d) v = 0;
    let s = nombre(v, d);
    if (m.type === 'evolution') s = (v > 0 ? '+' : '') + s;
    if (!unite) return s;
    const u = court ? uniteCourte(m) : m.unite;
    if (u.startsWith('%') || u.startsWith('€') || u === '‰') return s + INS + u;
    if (m.type === 'nombre' || !u || u === 'indice' || u === 'rapport') return s;
    return s + INS + u;
  }
  /** Valeur courte des graphiques et tuiles. */
  function valeurCourte(m, v) { return m.id === 'apl_mg' && v !== null && v !== undefined ? nombre(v, 1) : valeur(m, v, { court: true }); }
  const lieu = {
    a(n) { return /^(CC|CA|CU) /.test(n) ? 'dans la ' + n : n.startsWith('Métropole') ? 'dans la ' + n : /Métropole/.test(n) ? 'dans ' + n : n.startsWith('Le ') ? 'au ' + n.slice(3) : n.startsWith('Les ') ? 'aux ' + n.slice(4) : 'à ' + n; },
    de(n) {
      if (/^((CC|CA|CU) |Métropole)/.test(n)) return 'de la ' + n;
      if (n.startsWith('Le ')) return 'du ' + n.slice(3);
      if (n.startsWith('Les ')) return 'des ' + n.slice(4);
      return (/^([AEIOUYÀÂÄÉÈÊËÎÏÔÖÙÛÜŒÆ]|H[éyè]|Her|Hes|Hab|Hir)/.test(n) ? 'd’' : 'de ') + n;
    },
  };
  A.F = { nombre, valeur, valeurCourte, decimales, lieu, INS, ESP };
})(globalThis.ABS = globalThis.ABS || {});
