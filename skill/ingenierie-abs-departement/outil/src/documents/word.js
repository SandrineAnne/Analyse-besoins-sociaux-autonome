/* Documents Word : mêmes documents que la skill (documents.py), fabriqués dans le navigateur. */
(function (A) {
  'use strict';
  const X = () => window.BIB.docx, F = A.F, V = A.V, NUIT = '0B2545', ROUGE = 'C1121C', JAUNE = 'FFC533', OCRE = '8A5A00', BLANC = 'FFFFFF', TXT = '17202A', GRIS = '56616D', LIGNE = 'D9DDE2';
  const cm = (x) => Math.round(x * 567), px = (x) => Math.round(x * 37.795), RIEN = { style: 'none', size: 0, color: 'FFFFFF' };
  const SANS = { top: RIEN, bottom: RIEN, left: RIEN, right: RIEN };
  const run = (s, o = {}) => new (X().TextRun)({ text: A.V.lier(s), size: Math.round((o.t || 10.5) * 2), bold: !!o.g, italics: !!o.i, color: o.c || TXT, font: 'Arial' });
  const para = (c, o = {}) => new (X().Paragraph)({ children: Array.isArray(c) ? c : [run(c, o)], alignment: o.al, spacing: { before: Math.round((o.av || 0) * 20), after: Math.round((o.ap === undefined ? 6 : o.ap) * 20), line: o.li || 288, lineRule: 'auto' }, keepNext: o.kn, pageBreakBefore: o.pb, border: o.bas ? { bottom: { style: 'single', size: o.bas, color: NUIT, space: 6 } } : undefined, heading: o.h });
  const puces = (l, o = {}) => l.map((x) => new (X().Paragraph)({ children: [run(x, { t: o.t || 10.5 })], numbering: { reference: 'puces', level: 0 }, spacing: { after: Math.round((o.ap === undefined ? 6 : o.ap) * 20), line: 288, lineRule: 'auto' } }));
  const cell = (c, o = {}) => new (X().TableCell)({ children: c.length ? c : [para('', { ap: 0 })], width: { size: cm(o.w), type: 'dxa' }, borders: { ...SANS, ...(o.b || {}) }, margins: { top: o.mt ?? 60, bottom: o.mb ?? 60, left: o.ml ?? 100, right: o.mr ?? 100 }, verticalAlign: o.va, shading: o.f ? { type: 'clear', fill: o.f, color: 'auto' } : undefined });
  const table = (rows, larg, o = {}) => new (X().Table)({ rows: rows.map((r, k) => new (X().TableRow)({ children: r, cantSplit: true, tableHeader: !!o.entete && k === 0, height: o.hauts && o.hauts[k] ? { value: cm(o.hauts[k]), rule: 'exact' } : undefined })), columnWidths: larg.map(cm), width: { size: larg.reduce((a, b) => a + cm(b), 0), type: 'dxa' }, layout: 'fixed', borders: { ...SANS, insideHorizontal: RIEN, insideVertical: RIEN } });
  const trait = (c, s) => ({ style: 'single', size: s, color: c });
  async function image(svg, larg, { res = 1000, maxH = 0, alt = '' } = {}) {
    const p = await A.IMG.png(svg, res); let l = larg, h = larg * p.h / p.l; if (maxH && h > maxH) { l *= maxH / h; h = maxH; }
    return new (X().ImageRun)({ type: 'png', data: p.octets, transformation: { width: px(l), height: px(h) }, altText: { title: alt, description: alt, name: alt.slice(0, 40) || 'image' } });
  }
  /** Image posée derrière le texte, à partir du bord de la feuille. */
  async function fond(svg, larg, haut, res, alt, vu = haut) {
    if (vu !== haut) svg = svg.replace(/viewBox="0 0 (\d+) (\d+)" width="\d+" height="\d+"/, (_, a, b) => `viewBox="0 0 ${a} ${Math.round(b * vu / haut)}" width="${a}" height="${Math.round(b * vu / haut)}"`);
    const p = await A.IMG.png(svg, res);
    return new (X().ImageRun)({ type: 'png', data: p.octets, transformation: { width: px(larg), height: px(vu) }, altText: { title: alt, description: alt, name: 'fond' }, floating: { horizontalPosition: { relative: 'page', offset: 0 }, verticalPosition: { relative: 'page', offset: 0 }, behindDocument: true, allowOverlap: true } });
  }
  /** Logo de la commune sur un carton blanc : il reste lisible sur la carte. */
  const logoBlanc = (logo, l, h) => [table([[cell([para([logoRun(logo, l - .7, h - .6)], { al: X().AlignmentType.CENTER, ap: 0 })], { w: l, f: BLANC, va: 'center', mt: 120, mb: 120 })]], [l]), ancre([], false)];
  const ancre = (enf, saut) => new (X().Paragraph)({ children: enf, pageBreakBefore: saut, spacing: { before: 0, after: 0, line: 20, lineRule: 'exact' } });
  const logoRun = (logo, larg, maxH) => { let l = larg, h = larg * logo.h / logo.l; if (h > maxH) { l *= maxH / h; h = maxH; } return new (X().ImageRun)({ type: logo.url.startsWith('data:image/png') ? 'png' : 'jpg', data: A.IMG.octets(logo.url), transformation: { width: px(l), height: px(h) }, altText: { title: 'Logo', description: 'Logo', name: 'logo' } }); };
  const ico = (nom, l, alt = '') => image(V.icone(nom, 192), l, { res: 180, alt });
  async function icoFond(nom, l, a, b) { const p = await A.IMG.png(V.icone(nom, 192, a, b), 220, null); return new (X().ImageRun)({ type: 'png', data: p.octets, transformation: { width: px(l), height: px(l) }, altText: { title: nom, description: '', name: 'icone' } }); }
  /** Contexte commun à tous les documents d'une commune. */
  function contexte(T, projet) {
    const ap0 = A.D.P.appui, ap = ap0 && !(ap0.hors || []).includes(T.epci ? T.epci.code : T.code) ? ap0 : null, logo = projet.logo || (ap && ap.logo) || null, aut = ap ? 'Auteur : ' + [ap.organisme, ap.offre].filter(Boolean).join(', ') + '.' : 'Carte produite avec ABS autonome.';
    const sans = /^commune\b/i.test(projet.auteur || '');
    return { sans, conseil: sans ? 'conseil municipal' : 'conseil d’administration', T, p: projet, v: A.PROJET.vue(T, projet), logo, aut, ap, mention: ap ? ap.mention : '', ccas: T.interco ? 'CIAS' : 'CCAS', annee: new Date().getFullYear() };
  }
  const carteSvg = (C, th, h) => A.K.carte(C.T, th, { hauteur: h, logo: C.logo, auteur: C.aut });
  const BANDE = 4.5;
  /** Ouverture de page : bandeau pleine largeur, fond de carte de la commune, titre en grand. Jaune dans le cahier de concertation. */
  async function titrePage(C, icone, sur, titre, o = {}) {
    const j = C.ton === 'jaune', c1 = j ? NUIT : BLANC, h = o.h || BANDE, st = o.statut, t = run(titre, { t: titre.length > 74 ? 17 : titre.length > 44 ? 19 : 24, g: 1, c: c1 });
    C.bande = C.bande || A.K.affiche(C.T, { largeur: 1050, hauteur: 235, ton: j ? 'jaune' : 'nuit', x: 1, y: .55, etendue: 1.35, nu: true });
    return [ancre([await fond(C.bande, 21, BANDE, 1300, 'Bandeau', h)], o.saut !== false),
      table([[cell([para([run(sur, { t: 11, g: 1, c: j ? NUIT : JAUNE })], { ap: 4 }), new (X().Paragraph)({ heading: 'Heading1', spacing: { before: 0, after: 80, line: 252, lineRule: 'auto' }, children: o.ancre ? [new (X().Bookmark)({ id: o.ancre, children: [t] })] : [t] })].concat(st ? [para(st[2] + '  ' + st[0], { t: 11, g: 1, c: c1, ap: 0 })] : []), { w: 13.4, ml: 0, mt: 0, mb: 0, va: 'center' }), cell([], { w: 3.6 })]], [13.4, 3.6], { hauts: [h - 1.5] }), para('', { ap: o.gap === undefined ? 7 : o.gap, li: 300 })];
  }
  const SYMB = (c) => String(c).replace('ED6E6C', '7A1F5C').replace('E09A00', '8A5A00').replace('1F9DB2', '1F6F5C').replace('#', '');
  function tuiles(l, n, taille = 20) {
    const w = 17 / n, rows = []; for (let k = 0; k < l.length; k += n) rows.push(Array.from({ length: n }, (_, j) => { const x = l[k + j]; return x ? cell([para([run(x[0], { t: taille, g: 1, c: ROUGE })].concat(x[3] ? [run('  ' + x[3], { t: 11, g: 1, c: SYMB(x[4]) })] : []), { ap: 1 }), para(x[1], { t: 9.5, g: 1, ap: 1, li: 260 }), para(x[2] || '', { t: 9, c: GRIS, ap: n > 3 ? 8 : 4 })], { w, ml: j ? 90 : 0, mr: 90, b: { top: trait(NUIT, 12) } }) : cell([], { w }); }));
    return [table(rows, Array(n).fill(w)), para('', { ap: 4 })];
  }
  /** Le premier chiffre en très grand, les suivants à côté : on sait où regarder. */
  function vedette(it) {
    const n = it.length; if (n < 2) return tuiles(it, 2, 30);
    const a = it[0], L = a[0].length, l1 = n === 2 ? 9 : n === 3 ? 7 : 6.2, w = (17 - l1) / (n - 1), sy = (x, t) => (x[3] ? [run(' ' + x[3], { t, g: 1, c: SYMB(x[4]) })] : []);
    return [table([[cell([para([run(a[0], { t: L < 6 ? 44 : L < 8 ? 37 : 31, g: 1, c: ROUGE })].concat(sy(a, 14)), { ap: 0, li: 228 }), para(a[1], { t: 11, g: 1, ap: 1, li: 260 }), para(a[2] || '', { t: 10, c: GRIS, ap: 2 })], { w: l1, ml: 0, mt: 0, va: 'top' })].concat(it.slice(1).map((x) => cell([para([run(x[0], { t: n > 3 ? 18 : 22, g: 1, c: ROUGE })].concat(sy(x, 11)), { ap: 1, av: L < 6 ? 15 : L < 8 ? 10 : 6 }), para(x[1], { t: 9.5, g: 1, ap: 1, li: 260 }), para(x[2] || '', { t: 9, c: GRIS, ap: 2 })], { w, ml: 110, b: { left: trait(LIGNE, 6) }, va: 'top' })))], [l1].concat(Array(n - 1).fill(w))), para('', { ap: 3 })];
  }
  /** Bloc de couleur : jaune pour ce qui se débat, gris très clair pour le reste. */
  async function encadre(titre, l, icone = 'question', coul = JAUNE, t = 10.5) {
    return [table([[cell([para([await icoFond(icone, 1, '#0B2545', coul === JAUNE ? '#C1121C' : '#E39B00')], { ap: 0 })], { w: 1.9, f: coul, mt: 150, ml: 190 }), cell([para(titre, { t: 13, g: 1, c: NUIT, ap: 5 })].concat(puces(l, { t, ap: 4 })), { w: 15.1, f: coul, mt: 150, mb: 90, mr: 200 })]], [1.9, 15.1]), para('', { ap: 2, li: 200 })];
  }
  const NEUTRE = 'EEF1F4';
  const lignes = (n, h = 20) => Array.from({ length: n }, (_, k) => new (X().Paragraph)({ children: [], spacing: { before: h * 20, after: 0 }, border: { bottom: { style: 'dotted', size: 6, color: k % 2 ? '9AA5B0' : '9AA5B1', space: 1 } } })); // deux teintes voisines : Word fusionne les bordures identiques
  function grille(entetes, corps, larg, { al = [], t = 9 } = {}) {
    const D = X().AlignmentType, a = (k) => (al[k] === 'd' ? D.RIGHT : D.LEFT);
    return table([entetes.map((h, k) => cell([para(h, { t, g: 1, c: 'FFFFFF', al: a(k), ap: 0 })], { w: larg[k], f: NUIT, va: 'center' }))].concat(corps.map((l, i) => l.map((c, k) => { const o = typeof c === 'object' && c !== null ? c : { s: c }; return cell([para(o.s ?? '', { t, g: o.g, i: o.i, al: a(k), ap: 0, li: 252 })], { w: larg[k], f: o.f || (i % 2 ? 'F4F6F8' : undefined), b: { bottom: trait(LIGNE, 4) }, mt: 45, mb: 45 }); }))), larg, { entete: true });
  }
  async function fabriquer(sections, pied) {
    const { Document, Packer, Footer, PageNumber } = X();
    const foot = () => new Footer({ children: [new (X().Paragraph)({ children: [run(pied + '   ·   page ', { t: 8, c: GRIS }), new (X().TextRun)({ children: [PageNumber.CURRENT], size: 16, color: GRIS, font: 'Arial' })] })] });
    const doc = new Document({ creator: 'ABS autonome', title: pied, language: { value: 'fr-FR' },
      styles: { default: { document: { run: { font: 'Arial', size: 21, color: TXT } }, heading1: { run: { font: 'Arial', bold: true, color: NUIT, size: 32 }, paragraph: { spacing: { before: 0, after: 120 } } }, heading2: { run: { font: 'Arial', bold: true, color: NUIT, size: 26 }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true } } } },
      numbering: { config: [{ reference: 'puces', levels: [{ level: 0, format: 'bullet', text: '•', alignment: 'left', style: { run: { color: ROUGE, bold: true, font: 'Arial' }, paragraph: { indent: { left: 340, hanging: 220 } } } }] }] },
      sections: sections.map((s) => ({ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: cm(s.haut || 1.2), bottom: cm(s.plein ? .6 : 1.5), left: cm(2), right: cm(2), footer: cm(.8) } } }, footers: { default: s.plein ? new Footer({ children: [] }) : foot() }, children: s.contenu })) });
    return Packer.toBlob(doc);
  }
  const ETAPES = (C) => [['Maintenant', 'Relire et compléter', 'Le ' + C.ccas + ' ajoute ses chiffres d’activité et ses observations.'], ['2 à 3 mois', 'Concerter', 'Réunion ou entretiens avec les partenaires et des habitants.'], ['Ensuite', 'Choisir', 'Les élus retiennent deux ou trois priorités.'], ['Avant le 31/12/2027', 'Présenter', 'Rapport présenté au conseil d’administration, qui délibère.'], ['Chaque année', 'Suivre', 'Un thème approfondi au moment du budget.']];
  /** Couverture pleine page : la carte des communes voisines et le panneau planté sur la commune. */
  async function couverture(C, sur, titre, infos, statut) {
    const j = C.ton === 'jaune', c1 = j ? NUIT : BLANC, c2 = j ? NUIT : JAUNE, l = infos.filter(Boolean), th = C.T.nom.length;
    const haut = [para(sur, { t: 13, g: 1, c: c2, ap: 10 }), ...titre.split('|').map((x, k, a) => para(x, { t: 34, g: 1, c: c1, ap: k === a.length - 1 ? 10 : 0, li: 250 })), para(C.T.nom, { t: th > 34 ? 15 : 18, c: c1, ap: 0 })];
    const bas = l.map((x, k) => para(x, { t: k ? 10.5 : 13, g: !k, c: c1, ap: 3 })).concat(statut && !C.p.relu ? [para('Version de travail : premier jet préparé à partir des données publiques, à relire et à compléter avec les partenaires.', { t: 10.5, g: 1, c: c2, av: 5, ap: 3 })] : [], [para(A.K.creditAffiche(), { t: 8, c: c1, av: 5, ap: 0 })]);
    return [ancre([await fond(A.K.affiche(C.T, { ton: j ? 'jaune' : 'nuit', y: .6, socle: .8 }), 21, 29.7, 1500, 'Carte des communes voisines ' + F.lieu.de(C.T.nom) + ', avec le panneau d’entrée de ville')], false),
      table([[cell(haut, { w: 17, ml: 0, mr: 0 })]], [17], { hauts: [21.5] }), ancre([], false), C.logo ? table([[cell(bas, { w: 12.8, ml: 0, va: 'bottom' }), cell(logoBlanc(C.logo, 4, 2.4), { w: 4.2, ml: 0, mr: 0, va: 'bottom' })]], [12.8, 4.2], { hauts: [5] }) : table([[cell(bas, { w: 17, ml: 0, va: 'bottom' })]], [17], { hauts: [5] })];
  }
  async function coupOeil(C, titre = true) {
    const out = titre ? await titrePage(C, 'loupe', 'L’essentiel', C.T.nom + ' d’un coup d’œil', { ancre: 'essentiel' }) : [];
    out.push(...tuiles(C.T.f.cc, 4, titre ? 23 : 20)); const s = V.centHabitants(C.T);
    if (s) out.push(para('Si ' + C.T.nom + ' comptait 100 habitants', { t: 15, g: 1, c: NUIT, ap: 8, av: 4 }), para([await image(s, 17, { res: 1700, alt: 'Répartition par âge de 100 habitants' })], { ap: 8 }));
    return out;
  }
  async function dixThemes(C) {
    const out = await titrePage(C, 'carte', 'L’essentiel', 'Dix thèmes, une lecture rapide', { ancre: 'themes' });
    out.push(para('Chaque thème compare ' + C.T.nom + ' ' + A.D.rep('à son département', 'à la France') + '. Un repère signale un sujet à examiner ensemble : ce n’est pas un jugement.', { ap: 8 }));
    const b = { bottom: trait(LIGNE, 4) }, o = { b, va: 'center', mt: 110, mb: 110 };
    out.push(table(await Promise.all(C.T.themes.map(async (t) => { const s = A.STATUTS[t.s]; return [cell([para([await ico(t.code, .8)], { ap: 0 })], { ...o, w: 1.3 }), cell([para([new (X().InternalHyperlink)({ anchor: 'theme_' + t.code, children: [run(t.nom, { t: 11, g: 1, c: NUIT })] })], { ap: 0 })], { ...o, w: 4.2 }), cell([para(C.v.message(t.code), { t: 10, ap: 0 })], { ...o, w: 7 }), cell([para([run(s[2] + ' ', { t: 11, g: 1, c: s[1].slice(1) }), run(s[0], { t: 9.5, g: 1 })], { ap: 0 })], { ...o, w: 4.5 })]; })), [1.3, 4.2, 7, 4.5]));
    return out;
  }
  const phrasesGraphe = (T, c) => T.f.th[c].ng;
  async function visuels(C, c, h) {
    const g = V.theme(C.T, c), m = carteSvg(C, c, h), out = [];
    if (g && m) out.push(table([[cell([para([await image(g, 7.4, { maxH: .0212 * (h + 110), alt: 'Graphique : ' + C.T.f.th[c].t })], { ap: 0 })], { w: 7.75, ml: 70, mr: 20 }), cell([para([await image(m, 8.7, { maxH: .0212 * (h + 180), res: 1000, alt: 'Carte : ' + A.K.titre(c) })], { al: X().AlignmentType.RIGHT, ap: 0 })], { w: 9.25, mr: 0 })]], [7.75, 9.25]));
    else if (g || m) out.push(para([await image(g || m, 9.5, { maxH: Math.min(8, .0212 * (h + 110)), alt: 'Graphique' })], { al: X().AlignmentType.CENTER }));
    const n = phrasesGraphe(C.T, c); if (n.length) out.push(para('n.d. = non disponible. ' + n.join(' '), { t: 8.5, c: GRIS, av: 4, ap: 0 }));
    return out;
  }
  /** Bloc « Les chiffres de la commune » d'un thème : graphique, phrases, observations, acteurs ajoutés (RG-03, RG-08). */
  async function blocLocal(C, c, max = 6) {
    const r = C.v.rubriques(c), out = [], obs = C.v.observations(c), ac = C.v.acteurs(c); if (!r.length && !obs.length && !ac.length) return out;
    if (r.length) { out.push(para((C.T.themes.find((x) => x.code === c) || {}).nom + ' : les chiffres ' + (C.T.interco ? 'du territoire' : 'de la commune') + ' · donnée locale', { t: 13, g: 1, c: ROUGE, av: 10, ap: 6, kn: true }), para([await image(V.local(r.slice(0, max)), 17, { res: 1500, alt: 'Chiffres fournis par la commune' })], { ap: 6 }), ...puces(C.v.phrasesLocales(c), { t: 10, ap: 4 })); }
    if (obs.length) out.push(para('Ce que disent les acteurs du territoire', { t: 12, g: 1, c: ROUGE, av: 8, ap: 4, kn: true }), ...puces(obs, { t: 10, ap: 4 }));
    if (ac.length) out.push(para('Acteurs et services ajoutés par la commune', { t: 12, g: 1, c: ROUGE, av: 8, ap: 4, kn: true }), ...puces(ac.map((x) => x.nom + (x.type ? ' : ' + x.type : '') + (x.commune ? ' (' + x.commune + ')' : '')), { t: 10, ap: 3 }));
    return out;
  }
  async function pageTheme(C, t) {
    const c = t.code, q = C.v.questions(c), ph = C.v.commentaires(c), it = t.u.map((x) => x.slice()), nl = phrasesGraphe(C.T, c).length > 0;
    const h = Math.max(215, 366 - 45 * nl - 55 * (q.length > 2) - 45 * (q.length > 2 && nl) - 28 * Math.max(0, ph.length - 3) - 22 * it.some((x) => x[1].length > 42) - 16 * ph.filter((x) => x.length > 92).length - 20 * (C.v.message(c).length > 58));
    const out = await titrePage(C, c, t.nom, C.v.message(c), { statut: A.STATUTS[t.s], ancre: 'theme_' + c });
    if (it.length) out.push(...vedette(it));
    out.push(...await visuels(C, c, h), para('En clair', { t: 14, g: 1, c: NUIT, av: 8, ap: 5 }), ...puces(ph));
    if (q.length) out.push(...await encadre('Propositions à débattre avec les habitants et les partenaires', q));
    out.push(para([run('Pour aller plus loin : ', { t: 9, g: 1, c: GRIS }), new (X().InternalHyperlink)({ anchor: 'annexe_' + c, children: [run('tous les chiffres du thème, en annexe A', { t: 9, c: NUIT })] })], { ap: 0 }));
    return out.concat(await blocLocal(C, c));
  }
  async function sujets(C, o = {}) {
    const en = C.v.enjeux, out = o.titre === false ? [] : await titrePage(C, 'question', 'L’essentiel', 'Les sujets proposés au débat', { ancre: 'enjeux' });
    if (!en.length) out.push(para(C.T.f.se || 'Les données ne font pas ressortir d’écart marqué. Les priorités viendront de la concertation.', { ap: 10 }), ...await encadre('Comment choisir les sujets sans écart marqué ?', ['Partir du terrain : les demandes reçues en mairie, les remarques des associations, de l’école, des soignants.', 'Relire les dix thèmes : un chiffre dans la moyenne peut cacher des situations difficiles.', 'Retenir deux ou trois sujets, pas plus, et les écrire avec les mots des habitants.'], 'piste'));
    for (let k = 0; k < en.length; k++) { const x = en[k], b = { bottom: trait(LIGNE, 6) }; out.push(table([[cell([para(k + 1, { t: 34, g: 1, c: NUIT, ap: 0, li: 228 })], { w: 1.8, ml: 0, b, mt: 90, mb: 110 }), cell([para(x.titre, { t: 14, g: 1, c: NUIT, ap: 4 })].concat(x.constats.slice(0, 3).map((c) => para(c, { t: 10, ap: 2 })), x.questions[0] ? [new (X().Paragraph)({ children: [run('Proposition : ', { t: 10, g: 1, c: NUIT }), run(x.questions[0], { t: 10, c: NUIT })], shading: { type: 'clear', fill: JAUNE, color: 'auto' }, spacing: { before: 60, after: 0, line: 288, lineRule: 'auto' } })] : []), { w: 13.6, b, mt: 130, mb: 130 }), cell([para([await ico(x.theme, 1.2)], { al: X().AlignmentType.RIGHT, ap: 0 })], { w: 1.6, mr: 0, b, mt: 130 })]], [1.8, 13.6, 1.6])); }
    if (C.T.f.at.length) out.push(para('', { ap: 6 }), ...await encadre('Des points d’appui pour agir', C.T.f.at, 'partenaires', NEUTRE));
    return out;
  }
  function tableauTheme(C, c) {
    const T = C.T, ep = !!T.epci, FOND = { fort: 'EBD9E4', modere: 'FCEBC4', favorable: 'E0EFE8', tres_favorable: 'BFDFCF' };
    const l = T.inds.filter((i) => i.theme === c && !(i.valeurs.COM === null && i.valeurs.DEP === null)); if (!l.length) return [];
    const col = (n) => (n.length > 20 || Math.max(...n.split(/[\s-]/).map((m) => m.length)) > 9 ? (T.interco ? 'Interco.' : 'Commune') : n), vv = (i, n) => F.valeur(i, i.valeurs[n], { unite: false });
    return [grille(['Indicateur', col(T.nom)].concat(ep ? ['Interco.'] : [], T.sansDep ? ['France', 'Lecture'] : [T.dep.nom.length > 12 ? 'Départ.' : T.dep.nom, 'France', 'Lecture']), l.map((i) => [i.libelle + (i.unite === '%' ? '' : ' (' + i.unite + ')'), { s: vv(i, 'COM'), g: 1 }].concat(ep ? [vv(i, 'EPCI')] : [], (T.sansDep ? [] : [vv(i, 'DEP')]).concat([vv(i, 'FR'), i.sens ? { s: i.faible ? 'Effectif faible' : A.CLASSES[i.classe] || '', f: i.faible ? undefined : FOND[i.classe] } : { s: 'Contexte', i: 1 }]))), T.sansDep ? [8.1, 2.1, 2, 2.2, 2.6] : ep ? [6.2, 2.1, 1.9, 2.1, 2.2, 2.5] : [7.6, 2.3, 2.3, 2.3, 2.5], { al: ['', 'd'].concat(ep ? ['d'] : [], ['d', 'd']) })];
  }
  function deliberation(C) {
    const l = [(C.sans ? 'Le conseil municipal' : 'Le conseil d’administration du ' + (C.p.auteur || C.ccas)) + ',', 'Vu le code de l’action sociale et des familles, notamment ses articles L. 123-5 et R. 123-1 ;', 'Vu le rapport d’analyse des besoins sociaux présenté en séance ;', 'Après en avoir délibéré,', 'PREND ACTE de la présentation du rapport d’analyse des besoins sociaux ' + F.lieu.de(C.T.nom) + ' ;',
      'DÉCIDE de retenir comme orientations de travail les sujets suivants : ' + (C.p.relu && C.v.enjeux.length ? C.v.enjeux.map((e) => e.titre.charAt(0).toLowerCase() + e.titre.slice(1)).join(' ; ') : '[à compléter]') + ' ;', 'DEMANDE que des analyses complémentaires thématiques soient présentées lors des prochains débats d’orientation budgétaire.'];
    return l.map((x) => para(x, { ap: 8 }));
  }
  const h1 = (s, pb = true) => new (X().Paragraph)({ heading: 'Heading1', pageBreakBefore: pb, spacing: { after: 160 }, children: [run(s, { t: 16, g: 1, c: NUIT })] });
  const h2 = (s, id) => new (X().Paragraph)({ heading: 'Heading2', keepNext: true, spacing: { before: 220, after: 110 }, children: id ? [new (X().Bookmark)({ id, children: [run(s, { t: 13, g: 1, c: NUIT })] })] : [run(s, { t: 13, g: 1, c: NUIT })] });
  async function appui(C) {
    const a = C.ap, ax = C.T.f.ax || {}, out = []; if (!a) return out;
    out.push(para('L’appui ' + (/^Département/.test(a.organisme) ? 'du ' : 'de ') + a.organisme + (a.offre ? ' · ' + a.offre : ''), { t: 13, g: 1, c: NUIT, av: 14 }));
    for (const [t, l] of [['Dans la commune', ax.commune], ['Dans l’intercommunalité', ax.epci], ['Partout dans le département', a.actions_departement]]) if (l && l.length) out.push(para(t, { g: 1, ap: 3 }), ...puces(l.slice(0, 8).map((x) => x.titre + (x.detail ? ' : ' + x.detail : '')), { t: 10, ap: 3 }));
    if (a.note_actions) out.push(para(a.note_actions, { t: 9, i: 1, c: GRIS }));
    if (a.accompagnement) out.push(para(a.titre_accompagnement || 'Comment utiliser ce kit', { g: 1, ap: 3 }), ...puces(a.accompagnement, { t: 10, ap: 3 }));
    if (a.contact) out.push(para(a.contact, { t: 10, i: 1 }));
    return out;
  }
  async function rapport(C) {
    const T = C.T, P = A.D.P, S = [], date = new Date().toLocaleDateString('fr-FR');
    const couv = await couverture(C, 'Analyse des besoins sociaux', 'Comprendre les besoins,|en parler,|choisir ensemble', [C.p.auteur, 'Rapport pour le ' + C.conseil + ' · mandat 2026-2032', 'Données publiques préparées le ' + new Date(P.date + 'T12:00').toLocaleDateString('fr-FR') + ' · document produit le ' + date, C.mention], true);
    S.push(...await titrePage(C, 'services', 'Mode d’emploi', 'Lire ce rapport en trois minutes', { saut: false }), para('Ce rapport décrit la population ' + F.lieu.de(T.nom) + ' et ses besoins. Il sert de point de départ : les habitants, les élus et les partenaires disent ensuite ce que les chiffres ne montrent pas.', { ap: 8 }));
    const bl = [['loupe', 'L’essentiel', 'Les chiffres clés, les dix thèmes et les sujets à débattre.'], ['demo', 'Une page par thème', 'Trois chiffres, une carte, des phrases simples et des propositions à débattre.'], ['crayon', 'Les chiffres locaux', 'Ce que la commune et ses partenaires ont ajouté, marqué « donnée locale ».'], ['piste', 'Des pistes', 'Des idées à discuter, jamais des conclusions.'], ['partenaires', 'Les partenaires', 'Qui associer.'], ['carte', 'Les annexes', 'Tous les tableaux, les définitions, les sources et le projet de délibération.']], rb = [];
    for (let k = 0; k < bl.length; k += 2) rb.push((await Promise.all(bl.slice(k, k + 2).map(async (b) => [cell([para([await ico(b[0], .9)], { ap: 0 })], { w: 1.4 }), cell([para(b[1], { t: 11.5, g: 1, c: NUIT, ap: 2 }), para(b[2], { t: 10, ap: 6 })], { w: 7.1 })]))).flat());
    S.push(table(rb, [1.4, 7.1, 1.4, 7.1]), table([[cell([para('Le rouge, c’est ' + (T.interco ? 'votre territoire' : 'votre commune') + '.', { t: 12, g: 1, c: BLANC, ap: 1 }), para('Ses chiffres, ses barres, son contour sur les cartes : comme sur le panneau.', { t: 9.5, c: BLANC, ap: 0 })], { w: 8.5, f: ROUGE, mt: 140, mb: 140, ml: 200 }), cell([para('Le jaune, c’est ce qui se débat.', { t: 12, g: 1, c: NUIT, ap: 1 }), para('Des propositions, à garder, modifier ou écarter avec les habitants et les partenaires.', { t: 9.5, c: NUIT, ap: 0 })], { w: 8.5, f: JAUNE, mt: 140, mb: 140, ml: 200 })]], [8.5, 8.5]), para('Les repères utilisés', { t: 13, g: 1, c: NUIT, av: 12, ap: 5 }));
    const ex = { fort: 'Au moins un chiffre s’écarte nettement ' + A.D.rep('du département', 'de la moyenne nationale') + ', dans le sens du besoin.', surveiller: 'Un seul chiffre s’écarte un peu.', peu: 'Trop peu de personnes concernées : la connaissance du terrain prime.', proche: 'Pas d’écart notable.', favorable: 'Plusieurs chiffres sont meilleurs que ' + A.D.rep('dans le département', 'en France') + '.' };
    S.push(table(Object.entries(A.STATUTS).map(([k, s]) => [cell([para(s[2], { t: 13, g: 1, c: s[1].slice(1), ap: 0 })], { w: 1 }), cell([para(s[0], { g: 1, ap: 0 })], { w: 5.4 }), cell([para(ex[k], { t: 10, ap: 0 })], { w: 10.6 })]), [1, 5.4, 10.6]), para('', { ap: 6 }));
    S.push(...await encadre('Trois précautions de lecture', ['Un écart est un signal à examiner avec les partenaires, pas une conclusion.', '« n.d. » veut dire « non disponible ». Ce n’est ni un zéro ni un oubli : la raison est toujours donnée.', 'Aucune personne ne peut être reconnue : toutes les données sont des totaux.'], 'loupe', NEUTRE));
    S.push(...await coupOeil(C), ...puces(C.p.resume.slice(0, 5)), ...await dixThemes(C), ...await sujets(C));
    for (const t of T.themes) S.push(...await pageTheme(C, t));
    if (C.v.questionnaire.length || C.p.quartiers.length) {
      S.push(...await titrePage(C, 'crayon', 'Donnée locale', 'Ce que la commune a recueilli'));
      if (C.v.questionnaire.length) S.push(para('Les réponses au questionnaire', { t: 13, g: 1, c: ROUGE }), para([await image(V.questionnaire(C.v.questionnaire), 17, { res: 1500, maxH: 19, alt: 'Réponses au questionnaire' })]), para('Un questionnaire dit ce que pensent ceux qui ont répondu, pas l’ensemble des habitants.', { t: 9, c: GRIS }));
      if (C.p.quartiers.length) S.push(para('Des chiffres par quartier', { t: 13, g: 1, c: ROUGE, av: 10 }), grille(['Quartier', 'Chiffre', 'Valeur'], C.p.quartiers.map((q) => [q.quartier, q.indicateur, { s: (q.valeur > 0 && q.valeur < 5 && !/%|€/.test(q.unite) ? 'moins de 5' : F.nombre(q.valeur, Number.isInteger(q.valeur) ? 0 : 1)) + (q.unite ? ' ' + q.unite : ''), g: 1 }]), [5, 8, 4], { al: ['', '', 'd'] }));
    }
    S.push(...await titrePage(C, 'piste', 'Et maintenant ?', 'Des pistes à discuter', { ancre: 'pistes' }));
    for (const x of C.v.enjeux.filter((y) => y.piste)) { const b = { bottom: trait(LIGNE, 4) }; S.push(table([[cell([para([await ico(x.theme, 1)], { ap: 0 })], { w: 1.5, b, mt: 100, mb: 100 }), cell([para((T.themes.find((t) => t.code === x.theme) || {}).nom, { t: 11, g: 1, c: NUIT, ap: 2 }), para(x.piste, { t: 10, ap: 0 })], { w: 11, b, mt: 100, mb: 100 }), cell([para('Priorité pour le ' + C.ccas, { t: 9, g: 1, c: GRIS, ap: 2 }), para('☐ forte  ☐ moyenne  ☐ faible', { t: 8.5, ap: 0 })], { w: 4.5, b, mt: 100, mb: 100 })]], [1.5, 11, 4.5])); }
    S.push(para('Les prochaines étapes', { t: 13, g: 1, c: NUIT, av: 16, ap: 8 }), para([await image(V.frise(ETAPES(C)), 17, { res: 1700, alt: 'Calendrier de l’analyse' })]));
    S.push(...await titrePage(C, 'partenaires', 'Construire ensemble', 'Les partenaires à associer'), para('Le diagnostic se construit avec les acteurs de la prévention et du développement social (code de l’action sociale et des familles, article R. 123-1).', { ap: 8 }), ...puces(C.p.partenaires, { t: 10, ap: 4 }), ...await appui(C));
    // annexes
    S.push(...await titrePage(C, 'loupe', 'Annexes', 'Annexe A. Tous les chiffres, thème par thème', { ancre: 'annexes' }), para('La colonne « Lecture » compare le territoire ' + A.D.rep('au département', 'à la France') + ', dans le sens du besoin : « écart marqué » au-delà de 25 % d’écart, « écart modéré » entre 10 et 25 % (en points pour les évolutions). Les effectifs inférieurs à 20 ne sont pas comparés. « Contexte » : chiffre descriptif, sans jugement.', { t: 9.5, c: GRIS }));
    for (const t of T.themes) { S.push(h2(t.long, 'annexe_' + t.code), ...tableauTheme(C, t.code)); if (t.nt.length) S.push(para('Pourquoi « n.d. » (non disponible) ?', { t: 9, g: 1, av: 6, ap: 2, kn: true }), ...puces(t.nt, { t: 8.5, ap: 2 })); for (const [ti, l] of t.x) S.push(para(ti, { t: 10, g: 1, c: NUIT, av: 8, ap: 3, kn: true }), ...puces(l, { t: 9.5, ap: 2 })); }
    S.push(h1('Annexe B. Équipements et services de proximité'), grille(['Équipement', T.interco ? 'Interco.' : 'Commune'].concat(T.epci ? ['Interco.'] : [], [T.sansDep ? 'Ensemble' : T.dep.nom]), T.equipements.map((x) => [x.libelle, { s: F.nombre(x.COM), g: 1 }].concat(T.epci ? [F.nombre(x.EPCI)] : [], [F.nombre(x.DEP)])), T.epci ? [8.5, 2.6, 2.6, 3.3] : [10, 3.3, 3.7], { al: ['', 'd', 'd', 'd'], t: 8.5 }), para('Source : Insee, base permanente des équipements ' + (P.mil.bpe || '') + '.', { t: 9, c: GRIS, av: 4 }));
    S.push(h1('Annexe C. Cadre légal, méthode et sources'), para('Produit avec ABS autonome v@@VERSION@@ le ' + date + ' à partir des données publiques préparées le ' + new Date(P.date + 'T12:00').toLocaleDateString('fr-FR') + '.', { t: 9, c: GRIS, i: 1 }), ...puces(['Chaque centre communal ou intercommunal d’action sociale produit une analyse des besoins sociaux de toute la population de son territoire (code de l’action sociale et des familles, article R. 123-1).', 'Le rapport est présenté au conseil d’administration au cours de l’année civile qui suit le renouvellement général des conseils municipaux : pour le mandat ouvert en mars 2026, au plus tard le 31 décembre 2027.', 'Un CCAS est obligatoire dans toute commune de 1 500 habitants et plus (article L. 123-4).', 'Les phrases de ce document viennent de règles de calcul écrites, identiques pour toutes les communes. Aucune intelligence artificielle n’est utilisée.', 'Les chiffres marqués « donnée locale » ont été fournis par la commune ou ses partenaires. Un total de 1 à 4 personnes est écrit « moins de 5 ».', 'Les données publiques peuvent évoluer : vérifier s’il existe une version plus récente avant la présentation.'], { t: 10 }));
    S.push(...puces(Object.values(P.sources).map((s) => s[0] + ' — ' + s[1]), { t: 8.5, ap: 1 }));
    S.push(h1('Annexe D. Définitions des indicateurs'), grille(['Indicateur', 'Définition', 'Source'], T.inds.map((i) => [i.libelle, i.definition, (P.sources[i.source] || [''])[0] + ', ' + i.millesime]), [4.5, 8, 4.5], { t: 8 }));
    S.push(h1('Annexe E. Ce qu’il reste à compléter'), para('En gras : indispensable pour que l’analyse soit conforme et présentable au conseil d’administration.', { i: 1 }), grille(['', 'À faire', 'Qui', 'Pourquoi'], T.f.ac.map((x) => ['☐', { s: x[1], g: x[0] === 1 }, x[2], x[3]]), [.8, 8.2, 3.2, 4.8], { t: 8.5 }));
    S.push(h1('Annexe F. Projet de délibération du conseil d’administration'), ...deliberation(C));
    return fabriquer([{ contenu: couv, plein: true, haut: 1.8 }, { contenu: S }], 'Analyse des besoins sociaux · ' + T.nom + ' · produit avec ABS autonome' + (C.p.relu ? '' : ' · version de travail'));
  }
  async function synthese(C) {
    const T = C.T, D = X().AlignmentType, en = C.v.enjeux, S = [ancre([await fond(A.K.affiche(T, { largeur: 1200, hauteur: 515, x: .68, y: .68, etendue: .95, pl: .42, ph: .17, mini: .43 }), 21, 9, 1700, 'Carte des communes voisines ' + F.lieu.de(T.nom) + ', avec le panneau d’entrée de ville')], false),
      table([[cell([para('Analyse des besoins sociaux', { t: 11, g: 1, c: JAUNE, ap: 6 }), para('La synthèse pour les élus', { t: 26, g: 1, c: BLANC, ap: 8, li: 240 }), para(T.nom, { t: 14, c: BLANC, ap: C.logo ? 10 : 0 })].concat(C.logo ? logoBlanc(C.logo, 3.4, 1.7) : []), { w: 6.6, ml: 0 }), cell([], { w: 10.4 })]], [6.6, 10.4], { hauts: [7.7] }), para('', { ap: 0, li: 240 })];
    S.push(...await coupOeil(C, false), para('Ce qu’il faut retenir', { t: 14, g: 1, c: NUIT, av: 0, ap: 4 }));
    const loc = C.p.rubriques.length ? A.LOCAL.signaux(C.p.rubriques).slice(0, 1).flatMap((x) => A.LOCAL.phrases(T, x.r).slice(0, 1).map((s) => 'Donnée locale. ' + s)) : [];
    S.push(...puces((en.length ? C.p.resume.slice(0, 1).concat(['Sujets à examiner : ' + en.slice(0, 5).map((x) => T.themes.find((t) => t.code === x.theme).nom.toLowerCase()).join(' ; ') + '.'], en.slice(0, 2 - loc.length).map((x) => x.constats[0]).filter(Boolean)) : C.p.resume.slice(0, 4 - loc.length)).concat(loc), { t: 10, ap: 4 }));
    S.push(...await titrePage(C, 'question', T.nom, 'Les sujets proposés au débat', { h: 3.4, gap: 0 }));
    if (en.length) for (let k = 0; k < Math.min(5, en.length); k++) { const b = { bottom: trait(LIGNE, 4) }; S.push(table([[cell([para(k + 1, { t: 24, g: 1, c: NUIT, ap: 0, li: 228 })], { w: 1.4, ml: 0, b, mt: 50, mb: 50 }), cell([para(en[k].titre, { t: 12, g: 1, c: NUIT, ap: 2 })].concat(en[k].questions[0] ? [para(en[k].questions[0], { t: 9.5, ap: 0 })] : []), { w: 14.2, b, mt: 80, mb: 70 }), cell([para([await ico(en[k].theme, .9)], { al: D.RIGHT, ap: 0 })], { w: 1.4, mr: 0, b, mt: 80, mb: 70 })]], [1.4, 14.2, 1.4])); } else S.push(para(T.f.se, { t: 10 }));
    const th = en.length ? en[0].theme : 'demo', m = carteSvg(C, th, 300), pi = en.map((x) => x.piste).filter(Boolean).slice(0, 3);
    S.push(para('', { ap: 0, li: 160 }), table([[cell(pi.length ? [para('Des pistes à discuter', { t: 13, g: 1, c: NUIT, ap: 6 })].concat(puces(pi, { t: 9.5, ap: 4 })) : [para('Dix thèmes à parcourir ensemble', { t: 13, g: 1, c: NUIT, ap: 6 })].concat(puces(T.themes.map((t) => t.nom + ' : ' + A.STATUTS[t.s][0].toLowerCase()), { t: 9.5, ap: 3 })), { w: 8.8, ml: 0 }), cell([para(m ? [await image(m, 7.7, { maxH: 6.9, alt: 'Carte : ' + A.K.titre(th) })] : '', { al: D.RIGHT, ap: 0 })], { w: 8.2, mr: 0 })]], [8.8, 8.2]));
    S.push(para('Et maintenant ?', { t: 14, g: 1, c: NUIT, av: 6, ap: 4 }), para([await image(V.frise(ETAPES(C).map(([a, b]) => [a, b, ''])), 16, { res: 1600, alt: 'Étapes' })], { ap: 4 }), para('Sources : Insee, CNAF, DREES, ARS, DARES, FINESS, Annuaire Santé, SSMSI, ADEME, LOVAC, DGFiP, data·inclusion, Éducation nationale. Données regroupées ; aucune donnée personnelle. ' + (C.p.relu ? '' : 'Version de travail. ') + (C.mention ? C.mention + '.' : ''), { t: 7.5, c: GRIS, ap: 0 }));
    return fabriquer([{ contenu: S, haut: 1.2 }], 'Analyse des besoins sociaux · ' + T.nom + ' · synthèse');
  }
  async function concertation(C) {
    const T = C.T, en = C.v.enjeux.map((x) => x.theme); C = { ...C, ton: 'jaune', bande: null }; const S = [], couv = await couverture(C, 'Cahier de concertation', 'Parlons ensemble|des besoins|de nos habitants', ['Pour animer une rencontre avec les habitants, les associations et les partenaires', 'Tout est prêt à imprimer : déroulé, fiches par thème, vote, entretiens et questionnaire.', C.mention], false);
    S.push(...await titrePage(C, 'calendrier', 'Animer la rencontre', 'Une réunion d’une heure trente, clés en main', { saut: false }), para([await image(V.frise([['10 min', 'Accueillir', 'Rappeler le but et les règles : on parle de situations, jamais de personnes.'], ['15 min', 'Découvrir', 'Lire ensemble la page « d’un coup d’œil ».'], ['40 min', 'Débattre', 'Un groupe par fiche thématique : 15 à 20 minutes chacune.'], ['15 min', 'Choisir', 'Chacun place trois gommettes sur ses priorités.'], ['10 min', 'Conclure', 'Relire les idées et dire ce qui va suivre.']]), 17, { res: 1700, alt: 'Déroulé de la séance' })], { ap: 16 }));
    S.push(table([[cell([para('À préparer', { t: 12, g: 1, c: NUIT })].concat(puces(['Imprimer la page « d’un coup d’œil » en A3 et l’afficher.', 'Imprimer les fiches choisies : trois ou quatre suffisent.', 'Des feutres et trois gommettes par personne.', 'Un animateur, et un rapporteur par table.', 'Inviter en priorité les partenaires de la page « Qui inviter ».'], { t: 10 })), { w: 8.5, ml: 0 }), cell([para('Les règles du jeu', { t: 12, g: 1, c: NUIT })].concat(puces(['On parle de situations, jamais d’une personne que l’on pourrait reconnaître.', 'Les chiffres ouvrent la discussion : ils peuvent être contredits par le terrain.', 'Chacun s’exprime, les désaccords sont notés.', 'Les idées sont restituées aux participants.'], { t: 10 })), { w: 8.5 })]], [8.5, 8.5]), para('', { ap: 10 }), ...await encadre('Par quelles fiches commencer ?', en.length ? en.map((c) => T.themes.find((t) => t.code === c).nom + ' : ' + C.v.message(c)) : ['Aucun écart net ne ressort des données : choisissez avec les partenaires les thèmes qui les préoccupent.'], 'piste', NEUTRE));
    S.push(...await coupOeil(C), ...await dixThemes(C));
    for (const c of en.concat(T.themes.map((t) => t.code).filter((x) => !en.includes(x)))) {
      const t = T.themes.find((x) => x.code === c), nd = t.ng.length > 0, qs = C.v.questions(c).slice(0, 2), ha = 238 - 45 * nd - 18 * (C.v.message(c).length > 58) - 18 * t.u.some((x) => x[1].length > 42) - 14 * qs.filter((x) => x.length > 88).length, b = { top: trait(NUIT, 18), left: trait(LIGNE, 4), right: trait(LIGNE, 4), bottom: trait(LIGNE, 4) }, loc = C.v.phrasesLocales(c).slice(0, 2);
      S.push(...await titrePage(C, c, 'Fiche à débattre · ' + t.nom, C.v.message(c), { statut: A.STATUTS[t.s], ancre: 'theme_' + c }), ...(t.u.length ? vedette(t.u) : []), ...await visuels(C, c, Math.max(170, ha - 45 * (loc.length > 0))), ...(loc.length ? [para('Donnée locale', { t: 10, g: 1, c: ROUGE, av: 6, ap: 2 }), ...puces(loc, { t: 9.5, ap: 2 })] : []), ...await encadre('Propositions pour lancer l’échange', qs, 'question', JAUNE, 10));
      S.push(table([['Ce que nous observons', 'Ce qui existe déjà', 'Ce que nous pourrions faire'].map((x) => cell([para(x, { t: 10.5, g: 1, c: NUIT, ap: 0 })].concat(lignes(loc.length ? 4 : 5, 18)), { w: 5.66, b, mb: 100 }))], [5.66, 5.66, 5.66]), para('Pour notre groupe, ce sujet est :   ☐ une priorité    ☐ important    ☐ à suivre        Gommettes : ______', { t: 10, g: 1, av: 5, ap: 0 }));
    }
    const bb = { bottom: trait(LIGNE, 6), left: trait(LIGNE, 4), right: trait(LIGNE, 4) };
    S.push(...await titrePage(C, 'piste', 'En fin de rencontre', 'Nos priorités'), para('Compter les gommettes, puis écrire avec les participants les trois priorités retenues.', { ap: 8 }), table([['', 'La priorité', 'Une première action possible', 'Qui peut agir ?'].map((x, k) => cell([para(x, { g: 1, c: NUIT, ap: 0 })], { w: [1.2, 5.6, 5.6, 4.6][k], b: { bottom: trait(NUIT, 18) } }))].concat([1, 2, 3].map((n) => [1.2, 5.6, 5.6, 4.6].map((w, k) => cell(k ? lignes(5, 18) : [para(n, { t: 26, g: 1, c: NUIT })], { w, b: bb, mb: 120 })))), [1.2, 5.6, 5.6, 4.6]));
    S.push(...await titrePage(C, 'partenaires', 'Préparer', 'Qui inviter ?'), table([['', 'Partenaire', 'Contact', 'Présence confirmée'].map((x, k) => cell([para(x, { t: 10, g: 1, c: NUIT, ap: 0 })], { w: [.8, 8.9, 3.4, 3.9][k], b: { bottom: trait(NUIT, 18) } }))].concat(C.p.partenaires.map((x) => { const [a, ...r] = x.split(' : '), b = { bottom: trait(LIGNE, 4) }; return [cell([para('☐', { ap: 0 })], { w: .8, b }), cell([para(a, { t: 10, g: 1, ap: 1 })].concat(r.length ? [para(r.join(' : '), { t: 9, c: GRIS, ap: 0 })] : []), { w: 8.9, b }), cell([], { w: 3.4, b }), cell([], { w: 3.9, b })]; })), [.8, 8.9, 3.4, 3.9], { entete: true }));
    S.push(...await titrePage(C, 'question', 'Écouter', 'Proposition de guide d’entretien avec un partenaire'), para('Structure : __________________________     Date : ____________     Mené par : ________________', { t: 10, ap: 8 }));
    for (const q of ['Votre structure et son public dans la commune : combien de personnes, quelle évolution depuis trois ans ?', 'Quelles difficultés rencontrez-vous le plus souvent ?', 'Quels besoins restent sans réponse aujourd’hui, et pourquoi ?', 'Qu’est-ce qui fonctionne bien et devrait être gardé ou étendu ?', 'Que pourrions-nous mieux faire ensemble ?']) S.push(table([[cell([para(q, { t: 11, g: 1, c: NUIT, ap: 0 })].concat(lignes(3, 14)), { w: 17, mb: 80, b: { left: trait(JAUNE, 48) }, ml: 200 })]], [17]), para('', { ap: 4 }));
    S.push(...await titrePage(C, 'crayon', 'Proposition de questionnaire pour les habitants', 'Votre avis compte'), para('Cinq questions, deux minutes. Ce questionnaire est anonyme : n’écrivez ni nom, ni adresse, ni information sur votre santé.', { g: 1, ap: 8 }));
    [['Depuis un an, avez-vous renoncé à une démarche, à des soins ou à une aide ?', '☐ non      ☐ oui, à une démarche      ☐ oui, à des soins      ☐ oui, à une aide', 2], ['En cas de difficulté, savez-vous à qui vous adresser ?', '☐ oui      ☐ pas vraiment      ☐ non', 0], ['Quels services vous manquent près de chez vous ?', '', 3], ['Vous sentez-vous seul ou seule ?', '☐ jamais      ☐ parfois      ☐ souvent', 0], ['Une idée pour mieux vivre ' + F.lieu.a(T.nom) + ' ?', '', 3]].forEach(([q, c, n], k) => S.push(table([[cell([para(k + 1, { t: 24, g: 1, c: NUIT })], { w: 1.2 }), cell([para(q, { t: 11.5, g: 1, c: NUIT, ap: 3 })].concat(c ? [para(c, { t: 11, ap: 2 })] : [], lignes(n, 19)), { w: 15.8, mb: 120 })]], [1.2, 15.8])));
    S.push(para('Merci. À déposer à la mairie ou au ' + C.ccas + '. Les réponses peuvent ensuite être saisies dans ABS autonome.', { g: 1, c: NUIT, av: 8 }));
    return fabriquer([{ contenu: couv, plein: true, haut: 1.8 }, { contenu: S }], 'Cahier de concertation · ' + T.nom);
  }
  async function completer(C) {
    const T = C.T, faits = C.p.rubriques.length, S = await titrePage(C, 'crayon', 'À compléter · ' + T.nom, 'Ce que seuls le ' + C.ccas + ' et ses partenaires savent', { saut: false });
    S.push(...tuiles([[F.nombre(T.inds.filter((i) => i.valeurs.COM !== null).length), 'chiffres publics déjà prêts', A.D.rep('comparés au département et à la France', 'comparés à la France')], [F.nombre(faits), 'chiffres locaux ajoutés', faits ? 'saisis dans l’outil' : 'à saisir dans l’outil, étape 3'], ['31/12/2027', 'date limite', 'présentation au conseil d’administration']], 3));
    for (const [n, ti, ic] of [[1, 'Indispensable', 'calendrier'], [2, 'Utile pour enrichir', 'loupe'], [3, 'Pour aller plus loin', 'piste']]) { const l = T.f.ac.filter((x) => x[0] === n); if (l.length) S.push(para([await ico(ic, .6), run('   ' + ti, { t: 13, g: 1, c: NUIT })], { av: 10, ap: 5, kn: true }), grille(['', 'À faire', 'Qui', 'Pourquoi'], l.map((x) => ['☐', { s: x[1], g: n === 1 }, x[2], x[3]]), [.8, 8.2, 3.2, 4.8], { t: 9 })); }
    S.push(h1('Les chiffres d’activité à réunir'), para('Uniquement des totaux par année. Jamais de liste de personnes.', { t: 10 }));
    const a = C.annee, ans = [a - 2, a - 1, a].map(String); S.push(grille(['Chiffre'].concat(ans), A.RUBRIQUES.map((r) => { const x = C.p.rubriques.find((y) => y.id === r.id); return [r.libelle].concat(ans.map((y) => (x && x.valeurs[y] !== undefined ? A.LOCAL.montrer(r, x.valeurs[y]) : ''))); }), [9.5, 2.5, 2.5, 2.5], { al: ['', 'd', 'd', 'd'], t: 9 }));
    return fabriquer([{ contenu: S }], 'À compléter · ' + T.nom);
  }
  A.WORD = { contexte, rapport, synthese, concertation, completer };
})(globalThis.ABS = globalThis.ABS || {});
