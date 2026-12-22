/* Cartes par thème : la commune parmi ses voisines. Port de cartes.py ; classes par quintiles des communes du département. */
(function (A) {
  'use strict';
  const { t, svg, couper, largeurTexte, e, coul } = A.V, F = A.F, RAMPE = ['#EDF4E3', '#C3DDB4', '#84BD98', '#3C8C85', '#155064'];
  const C = {
    demo: ['evol_pop', 'Évolution de la population par an, %m', '%', 1, 'Insee, recensements', 'donnée absente'],
    menages: ['menages_seuls', 'Ménages d’une seule personne', '%', 0, 'Insee, recensement %m', 'moins de 50 ménages'],
    revenus: ['niveau_vie_median', 'Niveau de vie médian, par mois', '€', 0, 'Insee, Filosofi %m', 'moins de 100 habitants, ou non publié'],
    insertion: ['defm_abc', 'Inscrits à France Travail pour 100 habitants', '', 1, 'DARES, %m', 'moins de 5 inscrits'],
    logement: ['vacance_2ans', 'Logements privés vides depuis plus de 2 ans', '%', 1, 'LOVAC, édition %m', 'secret statistique'],
    enfance: ['part_y_lt20', 'Habitants de moins de 20 ans', '%', 0, 'Insee, recensement %m', 'donnée absente'],
    age: ['part_80plus', 'Habitants de 80 ans ou plus', '%', 1, 'Insee, recensement %m', 'donnée absente'],
    handicap: ['aah', 'Habitants couverts par l’allocation aux adultes handicapés', '%', 0, 'CNAF, %m', 'absent du fichier de la CAF'],
    sante: ['apl_mg', 'Consultations de généraliste accessibles par an et par habitant', '', 1, 'DREES, %m', 'donnée absente'],
    services: ['services_inclusion', 'Services d’insertion et d’accès aux droits recensés', '', 0, 'data·inclusion, %m', 'aucun'],
  };
  let geo = null;
  function contours() {
    if (geo) return geo;
    geo = {};
    for (const [c, polys] of Object.entries(A.D.P.contours)) geo[c] = polys.map((r) => { const o = []; let x = 0, y = 0; for (let i = 0; i < r.length; i += 2) { x += r[i]; y += r[i + 1]; o.push([x / 1e4, y / 1e4]); } return o; });
    return geo;
  }
  function valeurs(cle) {
    const k = A.D.P.meta.findIndex((m) => m.id === cle), out = {};
    for (const [c, f] of Object.entries(A.D.P.com)) {
      const v = f.v[k]; if (!v) continue;
      if (cle === 'defm_abc') { if (f.pg && v[1] >= 5) out[c] = 100 * v[1] / f.pg; }
      else if (cle === 'services_inclusion') out[c] = v[1] || 0;
      else if (v[0] !== null) { if (cle === 'menages_seuls' && !(v[2] >= 50)) continue; out[c] = cle === 'niveau_vie_median' ? Math.round(v[0] / 12) : v[0]; }
    }
    return out;
  }
  function carte(T, theme, { largeur = 440, hauteur = 500, logo = null, auteur = '' } = {}) {
    const d = C[theme]; if (!d) return null;
    const [cle, ti, u, dec, so, motif] = d, V = valeurs(cle), G = contours(), vals = Object.values(V).sort((a, b) => a - b);
    if (vals.length < 5) return null;
    const mil = (A.D.P.meta.find((m) => m.id === cle) || {}).millesime || '', titre = ti.replace('%m', mil), source = so.replace('%m', mil);
    const ici = T.interco ? null : T.code, groupe = T.membres.filter((c) => G[c]), dans = new Set(groupe);
    const pts = groupe.flatMap((c) => G[c].flat()); if (!pts.length) return null;
    let moy = 0; for (const q of pts) moy += q[1];
    const k = Math.cos(moy / pts.length * Math.PI / 180); let x1 = 1e9, x2 = -1e9, y1 = 1e9, y2 = -1e9;
    for (const [x, y] of pts) { x1 = Math.min(x1, x * k); x2 = Math.max(x2, x * k); y1 = Math.min(y1, y); y2 = Math.max(y2, y); }
    const lt = couper(titre, 15, largeur - 4, true, 2), ht = 28 + (lt.length > 1 ? 18 : 0), H = hauteur - 28, ech = Math.min(largeur / ((x2 - x1) * 1.1), H / ((y2 - y1) * 1.1)), cx = (x1 + x2) / 2, cy = (y1 + y2) / 2;
    const X = (x) => (x * k - cx) * ech + largeur / 2, Y = (y) => ht + H / 2 - (y - cy) * ech;
    const symb = cle === 'services_inclusion', entier = cle === 'aah', q = entier ? [0, 1, 2, 3] : [.2, .4, .6, .8].map((z) => vals[Math.min(vals.length - 1, Math.floor(vals.length * z))]);
    const id = 'c' + theme + Math.abs(T.code.split('').reduce((a, c) => a * 31 + c.charCodeAt(0) | 0, 7)) + hauteur;
    const teinte = (c) => symb ? (dans.has(c) ? '#F3F5F8' : '#FAFBFC') : V[c] === undefined ? `url(#${id}n)` : RAMPE[q.filter((s) => V[c] > s).length];
    const p = [`<defs><pattern id="${id}n" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#fff"/><path d="M0 0v8" stroke="#B6BECB" stroke-width="3"/></pattern><clipPath id="${id}c"><rect x="0" y="${ht}" width="${largeur}" height="${H}"/></clipPath></defs>`];
    lt.forEach((l, i) => p.push(t(0, 18 * (i + 1), l, 15, coul.TXT, true)));
    p.push(`<g clip-path="url(#${id}c)">`);
    const ch = {};
    for (const c of Object.keys(G)) {
      let a = 1e9, b = -1e9, m = 1e9, n = -1e9; for (const r of G[c]) for (const z of r) { const x = X(z[0]), y = Y(z[1]); a = Math.min(a, x); b = Math.max(b, x); m = Math.min(m, y); n = Math.max(n, y); }
      if (b < 0 || a > largeur || n < ht || m > ht + H) continue;
      ch[c] = G[c].map((r) => 'M' + r.map((z) => X(z[0]).toFixed(1) + ' ' + Y(z[1]).toFixed(1)).join('L') + 'Z').join('');
      if (!dans.has(c)) p.push(`<path d="${ch[c]}" fill="${teinte(c)}" stroke="#fff" stroke-width="1.2" opacity=".4"/>`);
    }
    const nd = Object.keys(ch).some((c) => V[c] === undefined), gr = groupe.filter((c) => ch[c]);
    if (groupe.length > 1) p.push(gr.map((c) => `<path d="${ch[c]}" fill="none" stroke="#0B2545" stroke-width="${T.interco ? 7 : 5}" stroke-linejoin="round"/>`).join(''));
    p.push(gr.map((c) => `<path d="${ch[c]}" fill="${teinte(c)}" stroke="#fff" stroke-width="1.2" stroke-linejoin="round"/>`).join(''));
    if (ici && ch[ici]) p.push(`<path d="${ch[ici]}" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round"/><path d="${ch[ici]}" fill="none" stroke="${coul.ROUGE}" stroke-width="5" stroke-linejoin="round"/>`);
    const centre = (c) => { const r = G[c].reduce((a, b) => (b.length > a.length ? b : a)); let a = 0, sx = 0, sy = 0; r.forEach(([xa, ya], i) => { const [xb, yb] = r[(i + 1) % r.length], w = xa * yb - xb * ya; a += w; sx += (xa + xb) * w; sy += (ya + yb) * w; }); return a ? [X(sx / (3 * a)), Y(sy / (3 * a))] : [X(r[0][0]), Y(r[0][1])]; };
    const vmax = symb ? Math.max(1, ...Object.keys(ch).map((c) => V[c] || 0)) : 1;
    if (symb) for (const c of Object.keys(ch).sort((a, b) => (V[b] || 0) - (V[a] || 0))) { const n = V[c]; if (!n) continue; const [x, y] = centre(c), r = 6 + 22 * Math.sqrt(n / vmax); p.push(`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}" fill="${c === ici ? coul.ROUGE : '#84BD98'}" fill-opacity=".85" stroke="#fff" stroke-width="1.5"/>`); if (r > 11 || c === ici) p.push(t(x, y + 5, n, 14, c === ici ? '#fff' : coul.TXT, true, 'middle')); }
    const pose = [[largeur - 44, ht, largeur, ht + 62], [0, ht + H - 34, 150, ht + H]];
    const nommer = (c, taille, gras, cl) => {
      if (!ch[c]) return; const nom = A.D.P.com[c].n; let [x, y] = centre(c); if (symb) y += 14 + 22 * Math.sqrt((V[c] || 0) / vmax);
      const w = largeurTexte(nom, taille, gras) / 2 + 4; x = Math.min(Math.max(x, w), largeur - w); const b = [x - w, y - taille, x + w, y + 5];
      if (c !== ici && pose.some((a) => !(b[2] < a[0] || b[0] > a[2] || b[3] < a[1] || b[1] > a[3]))) return;
      if (!(ht + 4 < b[1] && b[3] < ht + H - 4)) return; pose.push(b);
      p.push(`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${taille}" text-anchor="middle" font-weight="${gras ? 700 : 400}" stroke="#fff" stroke-width="4" stroke-linejoin="round" fill="#fff">${e(nom)}</text>`, t(x, y, nom, taille, cl, gras, 'middle'));
    };
    if (ici) nommer(ici, 17, true, coul.ROUGE);
    groupe.filter((c) => c !== ici).sort((a, b) => A.D.P.com[b].pg - A.D.P.com[a].pg).slice(0, 9).forEach((c) => nommer(c, 12.5, false, coul.TXT));
    const km = ech / 111.32, lg = [50, 20, 10, 5, 2, 1].find((n) => n * km < largeur * .22) || 1, yb = ht + H - 12;
    p.push(`<rect x="4" y="${yb - 24}" width="${(lg * km + 14).toFixed(1)}" height="30" fill="#fff" opacity=".85"/><path d="M10 ${yb - 6}v6h${(lg * km).toFixed(1)}v-6" fill="none" stroke="${coul.TXT}" stroke-width="2"/>`, t(10 + lg * km / 2, yb - 9, lg + ' km', 12, coul.TXT, false, 'middle'));
    p.push(`<rect x="${largeur - 40}" y="${ht + 4}" width="34" height="52" fill="#fff" opacity=".85"/><path d="M${largeur - 23} ${ht + 8}l9 24-9-6-9 6z" fill="${coul.NUIT}"/>`, t(largeur - 23, ht + 50, 'N', 13, coul.NUIT, true, 'middle'));
    p.push(`</g><rect x=".75" y="${ht}" width="${largeur - 1.5}" height="${H}" fill="none" stroke="#AEB6C3" stroke-width="1.5"/>`);
    const y = ht + H + 20;
    if (symb) p.push(`<circle cx="10" cy="${y - 5}" r="8" fill="#84BD98"/>`, t(26, y, 'Nombre de services recensés dans la commune', 13, coul.GRIS));
    else {
      const w = (largeur - (nd ? 64 : 0)) / 5; RAMPE.forEach((c, i) => p.push(`<rect x="${(i * w).toFixed(1)}" y="${y - 12}" width="${w.toFixed(1)}" height="12" fill="${c}" stroke="#fff"/>`));
      if (entier) ['0', '1', '2', '3', '4\u00a0% ou plus'].forEach((l, i) => p.push(t((i + .5) * w, y + 15, l, 12.5, coul.TXT, false, 'middle')));
      else { q.forEach((v, i) => p.push(t((i + 1) * w, y + 15, (cle === 'evol_pop' && v > 0 ? '+' : '') + F.nombre(v, dec) + (i === 3 && u ? F.INS + u : ''), 12.5, coul.TXT, false, 'middle'))); p.push(t(0, y + 15, 'moins', 12.5, coul.GRIS), t(5 * w, y + 15, 'plus', 12.5, coul.GRIS, false, 'end')); }
      if (nd) p.push(`<rect x="${(5 * w + 14).toFixed(1)}" y="${y - 12}" width="22" height="12" fill="url(#${id}n)" stroke="#B6BECB"/>`, t(5 * w + 42, y - 1, 'n.d.', 12.5, coul.TXT));
    }
    if (ici) p.push(`<path d="M0 ${y + 32}h22" stroke="${coul.ROUGE}" stroke-width="4"/>`, t(28, y + 36, T.nom, 12.5, coul.TXT));
    if (groupe.length > 1) { const x = ici ? 50 + largeurTexte(T.nom, 12.5) : 0; p.push(`<path d="M${x.toFixed(1)} ${y + 32}h22" stroke="#0B2545" stroke-width="4"/>`, t(x + 28, y + 36, 'limite de l’intercommunalité', 12.5, coul.TXT)); }
    const note = `Source : ${source}. ${nd && !symb ? 'n.d. : ' + motif + '. ' : ''}${entier || symb ? '' : 'Classes : cinq groupes égaux de communes du département. '}Communes hors du département non représentées. Contours : geo.api.gouv.fr. Projection : équirectangulaire locale (WGS 84). ${auteur}`;
    let yy = y + 54; const lw = logo ? 92 : 0;
    couper(note, 10.5, largeur - lw - 14, false, 7).forEach((l) => { p.push(t(0, yy, l, 10.5, coul.GRIS)); yy += 12.5; });
    if (logo) { const h = Math.min(60, lw * logo.h / logo.l), w = h * logo.l / logo.h; p.push(`<image x="${(largeur - w).toFixed(1)}" y="${y + 44}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" href="${logo.url}"/>`); yy = Math.max(yy, y + 52 + h); }
    return svg(largeur, Math.max(yy, y + 60), p.join(''), titre + ' : ' + T.nom + ' et les communes voisines');
  }
  /** Panneau d'entrée de ville, dessiné comme sur la route. Renvoie le dessin et sa taille. */
  function panneau(nom, larg, haut) {
    const s = String(nom).toLocaleUpperCase('fr-FR'); let tl = haut, l;
    for (;; tl -= 1) { l = couper(s, tl, larg, true, 9); if (tl < 12 || (l.length * tl * 1.12 <= haut * 1.35 && Math.max(...l.map((x) => largeurTexte(x, tl, true))) * 1.08 <= larg)) break; }
    const w = Math.max(...l.map((x) => largeurTexte(x, tl, true))) * 1.08 + tl * 1.7, h = l.length * tl * 1.12 + tl * 1.25, b = tl * .2;
    return { w, h, dessin: `<rect width="${w.toFixed(1)}" height="${h.toFixed(1)}" rx="${(tl * .42).toFixed(1)}" fill="#fff"/><rect x="${(b * .9).toFixed(1)}" y="${(b * .9).toFixed(1)}" width="${(w - b * 1.8).toFixed(1)}" height="${(h - b * 1.8).toFixed(1)}" rx="${(tl * .32).toFixed(1)}" fill="none" stroke="${coul.ROUGE}" stroke-width="${b.toFixed(1)}"/>` + l.map((x, i) => `<text x="${(w / 2).toFixed(1)}" y="${(tl * .62 + tl * .88 + i * tl * 1.12).toFixed(1)}" font-size="${tl}" font-weight="700" letter-spacing="${(tl * .03).toFixed(1)}" text-anchor="middle" fill="#111">${e(x)}</text>`).join('') };
  }
  const FONDS = { nuit: { f: '#0B2545', r: ['#0F2C50', '#13345B', '#183D67', '#1D4673', '#234F7E'], t: '#0B2545', v: ['#FFF3CF', '#FDD876', '#FAB40A', '#F0804F', '#D63F4A'], c: '#fff', p: '#A7AFBA' }, jaune: { f: '#FFC533', r: ['#FFCD4F', '#FFC533', '#FBBB20', '#F5B00F', '#EDA500'], t: '#FFD566', v: ['#29466B', '#1F3B5F', '#163153', '#0F294B', '#0B2545'], c: '#fff', p: '#6B7480' } };
  /** Affiche : la vraie carte des communes voisines, couvrant tout le cadre, et le panneau planté sur la commune. */
  function affiche(T, { largeur = 1050, hauteur = 1485, ton = 'nuit', x = .5, y = .66, etendue = .62, pl = .56, ph = .075, nu = false, socle = 0, mini = 0 } = {}) {
    const G = contours(), P = A.D.P, V = valeurs('part_80plus'), vals = Object.values(V).sort((a, b) => a - b), q = [.2, .4, .6, .8].map((z) => vals[Math.min(vals.length - 1, Math.floor(vals.length * z))] || 0), Z = FONDS[ton];
    const tous = Object.keys(G), gr = (T ? T.membres : tous).filter((c) => G[c]), ici = T && !T.interco && G[T.code] ? T.code : null, base = gr.length ? gr : tous;
    const pts = base.flatMap((c) => G[c].flat()); if (!pts.length) return svg(largeur, hauteur, `<rect width="${largeur}" height="${hauteur}" fill="${Z.f}"/>`, '');
    let x1 = 1e9, x2 = -1e9, y1 = 1e9, y2 = -1e9, m = 0; for (const z of pts) m += z[1]; const k = Math.cos(m / pts.length * Math.PI / 180);
    for (const [a, b] of pts) { x1 = Math.min(x1, a * k); x2 = Math.max(x2, a * k); y1 = Math.min(y1, b); y2 = Math.max(y2, b); }
    const bc = (c) => { let a = 1e9, b = -1e9, d = 1e9, f = -1e9; for (const r of G[c]) for (const z of r) { a = Math.min(a, z[0] * k); b = Math.max(b, z[0] * k); d = Math.min(d, z[1]); f = Math.max(f, z[1]); } return [(a + b) / 2, (d + f) / 2]; };
    const mil = [(x1 + x2) / 2, (y1 + y2) / 2], ce = ici ? bc(ici) : mil, [cx, cy] = [(mil[0] + ce[0]) / 2, (mil[1] + ce[1]) / 2]; let R = 2 * Math.max(x2 - cx, cx - x1, y2 - cy, cy - y1); if (gr.length < 2) R *= tous.length > 3 ? 7 : 1.3;
    const ech = Math.min(largeur, hauteur) * etendue / R, px = largeur * x, py = hauteur * y, X = (a) => (a * k - cx) * ech + px, Y = (b) => py - (b - cy) * ech;
    const p = [`<rect width="${largeur}" height="${hauteur}" fill="${Z.f}"/>`], dans = new Set(gr), haut = [];
    for (const c of tous) {
      const [a, b] = bc(c), dx = (a - cx) * ech + px, dy = py - (b - cy) * ech; if (dx < -largeur * .4 || dx > largeur * 1.4 || dy < -hauteur * .4 || dy > hauteur * 1.4) continue;
      const vif = gr.length < 2 ? Math.hypot(dx - px, dy - py) < Math.min(largeur, hauteur) * .34 : dans.has(c), n = V[c] === undefined ? 0 : q.filter((s) => V[c] > s).length, o = `<path d="${G[c].map((r) => 'M' + r.map((z) => X(z[0]).toFixed(1) + ' ' + Y(z[1]).toFixed(1)).join('L') + 'Z').join('')}" fill="${c === ici ? Z.c : (vif ? Z.v : Z.r)[n]}" stroke="${Z.t}" stroke-width="${vif ? 2 : 1.4}" stroke-linejoin="round"/>`;
      if (vif) haut.push(o); else p.push(o);
    }
    p.push(...haut); if (socle) p.push(`<rect y="${hauteur * socle}" width="${largeur}" height="${hauteur * (1 - socle) + 1}" fill="${Z.f}"/>`);
    if (T && !nu) { const s = panneau(T.nom, largeur * pl, hauteur * ph), qx = (ce[0] - cx) * ech + px, qy = py - (ce[1] - cy) * ech, ax = Math.min(Math.max(qx - s.w / 2, 24, largeur * mini), largeur - s.w - 24), pied = Math.min(largeur, hauteur) * .1, ay = Math.max(12, qy - pied - s.h), g = Math.max(7, s.h * .055); for (const z of [.24, .76]) p.push(`<rect x="${(ax + s.w * z - g / 2).toFixed(1)}" y="${ay + s.h - 4}" width="${g.toFixed(1)}" height="${pied + 4}" fill="${Z.p}"/>`); p.push(`<g transform="translate(${ax.toFixed(1)} ${ay.toFixed(1)})">${s.dessin}</g>`); }
    return svg(largeur, hauteur, p.join(''), T ? 'Carte des communes voisines, et panneau ' + T.nom : 'Carte des communes du département');
  }
  const creditAffiche = () => 'Carte de couverture : part des habitants de 80 ans ou plus, par commune (Insee, recensement ' + (A.D.P.mil.rp || '') + ').';
  A.K = { carte, affiche, panneau, creditAffiche, titre: (th) => (C[th] || ['', ''])[1].replace('%m', '').replace(/, $/, ''), oublier() { geo = null; } };
})(globalThis.ABS = globalThis.ABS || {});
