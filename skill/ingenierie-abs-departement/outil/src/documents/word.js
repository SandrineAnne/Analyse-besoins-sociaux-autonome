/* Documents Word : mêmes documents que la skill (documents.py), fabriqués dans le navigateur. */
(function (A) {
  'use strict';
  const X = () => window.BIB.docx, F = A.F, V = A.V, BLEU = '283583', TURQ = '44BDD0', TURQF = '157C8E', ROSE = 'ED6E6C', TXT = '1D2430', GRIS = '5B6470', LIGNE = 'D5DAE3';
  const cm = (x) => Math.round(x * 567), px = (x) => Math.round(x * 37.795), RIEN = { style: 'none', size: 0, color: 'FFFFFF' };
  const SANS = { top: RIEN, bottom: RIEN, left: RIEN, right: RIEN };
  const run = (s, o = {}) => new (X().TextRun)({ text: String(s ?? ''), size: Math.round((o.t || 10.5) * 2), bold: !!o.g, italics: !!o.i, color: o.c || TXT, font: 'Arial' });
  const para = (c, o = {}) => new (X().Paragraph)({ children: Array.isArray(c) ? c : [run(c, o)], alignment: o.al, spacing: { before: Math.round((o.av || 0) * 20), after: Math.round((o.ap === undefined ? 6 : o.ap) * 20), line: o.li || 288, lineRule: 'auto' }, keepNext: o.kn, pageBreakBefore: o.pb, border: o.bas ? { bottom: { style: 'single', size: o.bas, color: TURQ, space: 6 } } : undefined, heading: o.h });
  const puces = (l, o = {}) => l.map((x) => new (X().Paragraph)({ children: [run(x, { t: o.t || 10.5 })], numbering: { reference: 'puces', level: 0 }, spacing: { after: Math.round((o.ap === undefined ? 6 : o.ap) * 20), line: 288, lineRule: 'auto' } }));
  const cell = (c, o = {}) => new (X().TableCell)({ children: c.length ? c : [para('', { ap: 0 })], width: { size: cm(o.w), type: 'dxa' }, borders: { ...SANS, ...(o.b || {}) }, margins: { top: o.mt ?? 60, bottom: o.mb ?? 60, left: o.ml ?? 100, right: o.mr ?? 100 }, verticalAlign: o.va, shading: o.f ? { type: 'clear', fill: o.f, color: 'auto' } : undefined });
  const table = (rows, larg, o = {}) => new (X().Table)({ rows: rows.map((r, k) => new (X().TableRow)({ children: r, cantSplit: true, tableHeader: !!o.entete && k === 0 })), columnWidths: larg.map(cm), width: { size: larg.reduce((a, b) => a + cm(b), 0), type: 'dxa' }, layout: 'fixed', borders: { ...SANS, insideHorizontal: RIEN, insideVertical: RIEN } });
  const trait = (c, s) => ({ style: 'single', size: s, color: c });
  async function image(svg, larg, { res = 1000, maxH = 0, alt = '' } = {}) {
    const p = await A.IMG.png(svg, res); let l = larg, h = larg * p.h / p.l; if (maxH && h > maxH) { l *= maxH / h; h = maxH; }
    return new (X().ImageRun)({ type: 'png', data: p.octets, transformation: { width: px(l), height: px(h) }, altText: { title: alt, description: alt, name: alt.slice(0, 40) || 'image' } });
  }
  const logoRun = (logo, larg, maxH) => { let l = larg, h = larg * logo.h / logo.l; if (h > maxH) { l *= maxH / h; h = maxH; } return new (X().ImageRun)({ type: logo.url.startsWith('data:image/png') ? 'png' : 'jpg', data: A.IMG.octets(logo.url), transformation: { width: px(l), height: px(h) }, altText: { title: 'Logo', description: 'Logo', name: 'logo' } }); };
  const ico = (nom, l, alt = '') => image(V.icone(nom, 192), l, { res: 180, alt });
  /** Contexte commun à tous les documents d'une commune. */
  function contexte(T, projet) {
    const ap0 = A.D.P.appui, ap = ap0 && !(ap0.hors || []).includes(T.epci ? T.epci.code : T.code) ? ap0 : null, logo = projet.logo || (ap && ap.logo) || null, aut = ap ? 'Auteur : ' + [ap.organisme, ap.offre].filter(Boolean).join(', ') + '.' : 'Carte produite avec ABS autonome.';
    const sans = /^commune\b/i.test(projet.auteur || '');
    return { sans, conseil: sans ? 'conseil municipal' : 'conseil d’administration', T, p: projet, v: A.PROJET.vue(T, projet), logo, aut, ap, mention: ap ? ap.mention : '', ccas: T.interco ? 'CIAS' : 'CCAS', annee: new Date().getFullYear() };
  }
  const carteSvg = (C, th, h) => A.K.carte(C.T, th, { hauteur: h, logo: C.logo, auteur: C.aut });
  async function titrePage(C, icone, sur, titre, o = {}) {
    const st = o.statut, h = [run(sur, { t: 10, g: 1, c: TURQF })]; if (st) h.push(run('      ' + st[2] + ' ', { t: 11, g: 1, c: st[1].slice(1) }), run(st[0], { t: 9.5, g: 1, c: GRIS }));
    const t = run(titre, { t: titre.length > 62 ? 14 : 16, g: 1, c: BLEU });
    return [new (X().Paragraph)({ children: [], pageBreakBefore: o.saut !== false, spacing: { after: 0, line: 20, lineRule: 'exact' } }),
      table([[cell([para([await ico(icone, 1.15)], { ap: 0 })], { w: 1.6, ml: 0, b: { bottom: trait(TURQ, 12) }, va: 'center' }), cell([para(h, { ap: 1 }), new (X().Paragraph)({ heading: 'Heading1', spacing: { before: 0, after: 60 }, children: o.ancre ? [new (X().Bookmark)({ id: o.ancre, children: [t] })] : [t] })], { w: 15.4, b: { bottom: trait(TURQ, 12) }, va: 'center' })]], [1.6, 15.4]), para('', { ap: 4 })];
  }
  function tuiles(l, n, taille = 20) {
    const w = 17 / n, rows = []; for (let k = 0; k < l.length; k += n) rows.push(Array.from({ length: n }, (_, j) => { const x = l[k + j]; return x ? cell([para([run(x[0], { t: taille, g: 1, c: BLEU })].concat(x[3] ? [run('  ' + x[3], { t: 11, g: 1, c: String(x[4]).replace('ED6E6C', 'C4423F').replace('E09A00', 'A86F00').replace('1F9DB2', '157C8E') })] : []), { ap: 1 }), para(x[1], { t: 9, g: 1, ap: 1 }), para(x[2] || '', { t: 9, c: GRIS, ap: n > 3 ? 9 : 4 })], { w, ml: 130, b: { left: trait(TURQ, 18) } }) : cell([], { w }); }));
    return [table(rows, Array(n).fill(w)), para('', { ap: 4 })];
  }
  async function encadre(titre, l, icone = 'question', coul = TURQ, t = 10.5) {
    return [table([[cell([para([await ico(icone, .9)], { ap: 0 })], { w: 1.6, b: { left: trait(coul, 24), top: trait(LIGNE, 4), bottom: trait(LIGNE, 4) }, mt: 110 }), cell([para(titre, { t: 11.5, g: 1, c: BLEU, ap: 5 })].concat(puces(l, { t, ap: 4 })), { w: 15.4, b: { right: trait(LIGNE, 4), top: trait(LIGNE, 4), bottom: trait(LIGNE, 4) }, mt: 110, mb: 80 })]], [1.6, 15.4]), para('', { ap: 2, li: 200 })];
  }
  const lignes = (n, h = 20) => Array.from({ length: n }, (_, k) => new (X().Paragraph)({ children: [], spacing: { before: h * 20, after: 0 }, border: { bottom: { style: 'dotted', size: 6, color: k % 2 ? '9AA5B8' : '9AA5B7', space: 1 } } })); // deux teintes voisines : Word fusionne les bordures identiques
  function grille(entetes, corps, larg, { al = [], t = 9 } = {}) {
    const D = X().AlignmentType, a = (k) => (al[k] === 'd' ? D.RIGHT : D.LEFT);
    return table([entetes.map((h, k) => cell([para(h, { t, g: 1, c: 'FFFFFF', al: a(k), ap: 0 })], { w: larg[k], f: BLEU, va: 'center' }))].concat(corps.map((l, i) => l.map((c, k) => { const o = typeof c === 'object' && c !== null ? c : { s: c }; return cell([para(o.s ?? '', { t, g: o.g, i: o.i, al: a(k), ap: 0, li: 252 })], { w: larg[k], f: o.f || (i % 2 ? 'F5F6FA' : undefined), b: { bottom: trait(LIGNE, 4) }, mt: 45, mb: 45 }); }))), larg, { entete: true });
  }
  async function fabriquer(sections, pied) {
    const { Document, Packer, Footer, PageNumber } = X();
    const foot = () => new Footer({ children: [new (X().Paragraph)({ children: [run(pied + '   ·   page ', { t: 8, c: GRIS }), new (X().TextRun)({ children: [PageNumber.CURRENT], size: 16, color: GRIS, font: 'Arial' })] })] });
    const doc = new Document({ creator: 'ABS autonome', title: pied, language: { value: 'fr-FR' },
      styles: { default: { document: { run: { font: 'Arial', size: 21, color: TXT } }, heading1: { run: { font: 'Arial', bold: true, color: BLEU, size: 32 }, paragraph: { spacing: { before: 0, after: 120 } } }, heading2: { run: { font: 'Arial', bold: true, color: BLEU, size: 26 }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true } } } },
      numbering: { config: [{ reference: 'puces', levels: [{ level: 0, format: 'bullet', text: '•', alignment: 'left', style: { run: { color: TURQF, bold: true, font: 'Arial' }, paragraph: { indent: { left: 340, hanging: 220 } } } }] }] },
      sections: sections.map((s) => ({ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: cm(s.haut || 1.8), bottom: cm(1.6), left: cm(2), right: cm(2), footer: cm(.8) } } }, footers: { default: foot() }, children: s.contenu })) });
    return Packer.toBlob(doc);
  }
  const ETAPES = (C) => [['Maintenant', 'Relire et compléter', 'Le ' + C.ccas + ' ajoute ses chiffres d’activité et ses observations.'], ['2 à 3 mois', 'Concerter', 'Réunion ou entretiens avec les partenaires et des habitants.'], ['Ensuite', 'Choisir', 'Les élus retiennent deux ou trois priorités.'], ['Avant le 31/12/2027', 'Présenter', 'Rapport présenté au conseil d’administration, qui délibère.'], ['Chaque année', 'Suivre', 'Un thème approfondi au moment du budget.']];
  async function couverture(C, sur, titre, infos, statut) {
    const D = X().AlignmentType, out = [table([[cell([para(sur, { t: 12, g: 1, c: TURQF, ap: 0 })], { w: 11, ml: 0 }), cell([para(C.logo ? [logoRun(C.logo, 3.8, 2.2)] : '', { al: D.RIGHT, ap: 0 })], { w: 6, mr: 0 })]], [11, 6]), para('', { ap: 60 }), para(C.T.nom, { t: C.T.nom.length < 18 ? 38 : 28, g: 1, c: BLEU, ap: 4 }), para(titre, { t: 18, ap: 12 }), para([await image(A.ILLUSTRATION, 17, { res: 1700, alt: 'Dessin : un village au bord de l’eau et ses habitants' })], { ap: 6, bas: 18 }), para('', { ap: 4 })];
    infos.filter(Boolean).forEach((l, k) => out.push(para(l, { t: k ? 10.5 : 11.5, g: !k, c: k ? GRIS : TXT, ap: 3 })));
    out.push(para('', { ap: 14 }));
    const th = C.T.themes, rows = []; for (let k = 0; k < th.length; k += 5) rows.push(await Promise.all(th.slice(k, k + 5).map(async (t) => cell([para([await ico(t.code, .95)], { al: D.CENTER, ap: 2 }), para(t.nom, { t: 8.5, g: 1, c: BLEU, al: D.CENTER, ap: 4 })], { w: 3.4, ml: 30, mr: 30 }))));
    out.push(table(rows, Array(5).fill(3.4)));
    if (statut && !C.p.relu) out.push(para('', { ap: 8 }), ...await encadre('Version de travail', ['Premier jet préparé à partir des données publiques, à relire et à compléter avec les partenaires.'], 'crayon', ROSE));
    return out;
  }
  async function coupOeil(C, titre = true) {
    const out = titre ? await titrePage(C, 'loupe', 'L’essentiel', C.T.nom + ' d’un coup d’œil', { ancre: 'essentiel' }) : [];
    out.push(...tuiles(C.T.f.cc, 4, 18)); const s = V.centHabitants(C.T);
    if (s) out.push(para('Si ' + C.T.nom + ' comptait 100 habitants', { t: 13, g: 1, c: BLEU, ap: 8, av: 6 }), para([await image(s, 17, { res: 1700, alt: 'Répartition par âge de 100 habitants' })], { ap: 8 }));
    return out;
  }
  async function dixThemes(C) {
    const out = await titrePage(C, 'carte', 'L’essentiel', 'Dix thèmes, une lecture rapide', { ancre: 'themes' });
    out.push(para('Chaque thème compare ' + C.T.nom + ' ' + A.D.rep('à son département', 'à la France') + '. Un repère signale un sujet à examiner ensemble : ce n’est pas un jugement.', { ap: 8 }));
    const b = { bottom: trait(LIGNE, 4) }, o = { b, va: 'center', mt: 110, mb: 110 };
    out.push(table(await Promise.all(C.T.themes.map(async (t) => { const s = A.STATUTS[t.s]; return [cell([para([await ico(t.code, .8)], { ap: 0 })], { ...o, w: 1.3 }), cell([para([new (X().InternalHyperlink)({ anchor: 'theme_' + t.code, children: [run(t.nom, { t: 11, g: 1, c: BLEU })] })], { ap: 0 })], { ...o, w: 4.2 }), cell([para(C.v.message(t.code), { t: 10, ap: 0 })], { ...o, w: 7 }), cell([para([run(s[2] + ' ', { t: 11, g: 1, c: s[1].slice(1) }), run(s[0], { t: 9.5, g: 1 })], { ap: 0 })], { ...o, w: 4.5 })]; })), [1.3, 4.2, 7, 4.5]));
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
    if (r.length) { out.push(para((C.T.themes.find((x) => x.code === c) || {}).nom + ' : les chiffres ' + (C.T.interco ? 'du territoire' : 'de la commune') + ' · donnée locale', { t: 13, g: 1, c: TURQF, av: 10, ap: 6, kn: true }), para([await image(V.local(r.slice(0, max)), 17, { res: 1500, alt: 'Chiffres fournis par la commune' })], { ap: 6 }), ...puces(C.v.phrasesLocales(c), { t: 10, ap: 4 })); }
    if (obs.length) out.push(para('Ce que disent les acteurs du territoire', { t: 12, g: 1, c: TURQF, av: 8, ap: 4, kn: true }), ...puces(obs, { t: 10, ap: 4 }));
    if (ac.length) out.push(para('Acteurs et services ajoutés par la commune', { t: 12, g: 1, c: TURQF, av: 8, ap: 4, kn: true }), ...puces(ac.map((x) => x.nom + (x.type ? ' : ' + x.type : '') + (x.commune ? ' (' + x.commune + ')' : '')), { t: 10, ap: 3 }));
    return out;
  }
  async function pageTheme(C, t) {
    const c = t.code, q = C.v.questions(c), ph = C.v.commentaires(c), it = t.u.map((x) => x.slice()), nl = phrasesGraphe(C.T, c).length > 0;
    const h = Math.max(230, 420 - 45 * nl - 55 * (q.length > 2) - 45 * (q.length > 2 && nl) - 28 * Math.max(0, ph.length - 3) - 22 * it.some((x) => x[1].length > 42) - 16 * ph.filter((x) => x.length > 92).length - 20 * (C.v.message(c).length > 58));
    const out = await titrePage(C, c, t.nom, C.v.message(c), { statut: A.STATUTS[t.s], ancre: 'theme_' + c });
    if (it.length) out.push(...tuiles(it, Math.max(2, it.length), 19));
    out.push(...await visuels(C, c, h), para('En clair', { t: 13, g: 1, c: BLEU, av: 12, ap: 6 }), ...puces(ph));
    if (q.length) out.push(para('', { ap: 2, li: 160 }), ...await encadre('À débattre avec les habitants et les partenaires', q));
    out.push(para([run('Pour aller plus loin : ', { t: 9, g: 1, c: GRIS }), new (X().InternalHyperlink)({ anchor: 'annexe_' + c, children: [run('tous les chiffres du thème, en annexe A', { t: 9, c: TURQF })] })], { ap: 0 }));
    return out.concat(await blocLocal(C, c));
  }
  async function sujets(C, o = {}) {
    const en = C.v.enjeux, out = o.titre === false ? [] : await titrePage(C, 'question', 'L’essentiel', 'Les sujets à mettre en débat', { ancre: 'enjeux' });
    if (!en.length) out.push(para(C.T.f.se || 'Les données ne font pas ressortir d’écart marqué. Les priorités viendront de la concertation.', { ap: 10 }), ...await encadre('Comment choisir les sujets sans écart marqué ?', ['Partir du terrain : les demandes reçues en mairie, les remarques des associations, de l’école, des soignants.', 'Relire les dix thèmes : un chiffre dans la moyenne peut cacher des situations difficiles.', 'Retenir deux ou trois sujets, pas plus, et les écrire avec les mots des habitants.'], 'piste'));
    for (let k = 0; k < en.length; k++) { const x = en[k], b = { bottom: trait(LIGNE, 4) }; out.push(table([[cell([para([await ico(x.theme, 1.1)], { ap: 0 })], { w: 1.7, b, mt: 120, mb: 120 }), cell([para(k + 1 + '. ' + x.titre, { t: 12.5, g: 1, c: BLEU, ap: 4 })].concat(x.constats.slice(0, 3).map((c) => para(c, { t: 10, ap: 3 })), x.questions[0] ? [para([run('À débattre : ', { t: 10, g: 1, c: TURQF }), run(x.questions[0], { t: 10, i: 1 })], { ap: 2 })] : []), { w: 15.3, b, mt: 120, mb: 120 })]], [1.7, 15.3])); }
    if (C.T.f.at.length) out.push(para('', { ap: 6 }), ...await encadre('Des points d’appui pour agir', C.T.f.at, 'partenaires'));
    return out;
  }
  function tableauTheme(C, c) {
    const T = C.T, ep = !!T.epci, FOND = { fort: 'F8D4D3', modere: 'FDE7C7', favorable: 'E3F5F8', tres_favorable: 'C9EBF1' };
    const l = T.inds.filter((i) => i.theme === c && !(i.valeurs.COM === null && i.valeurs.DEP === null)); if (!l.length) return [];
    const col = (n) => (n.length > 20 || Math.max(...n.split(/[\s-]/).map((m) => m.length)) > 9 ? (T.interco ? 'Interco.' : 'Commune') : n), vv = (i, n) => F.valeur(i, i.valeurs[n], { unite: false });
    return [grille(['Indicateur', col(T.nom)].concat(ep ? ['Interco.'] : [], T.sansDep ? ['France', 'Lecture'] : [T.dep.nom.length > 12 ? 'Départ.' : T.dep.nom, 'France', 'Lecture']), l.map((i) => [i.libelle + (i.unite === '%' ? '' : ' (' + i.unite + ')'), { s: vv(i, 'COM'), g: 1 }].concat(ep ? [vv(i, 'EPCI')] : [], (T.sansDep ? [] : [vv(i, 'DEP')]).concat([vv(i, 'FR'), i.sens ? { s: i.faible ? 'Effectif faible' : A.CLASSES[i.classe] || '', f: i.faible ? undefined : FOND[i.classe] } : { s: 'Contexte', i: 1 }]))), T.sansDep ? [8.1, 2.1, 2, 2.2, 2.6] : ep ? [6.2, 2.1, 1.9, 2.1, 2.2, 2.5] : [7.6, 2.3, 2.3, 2.3, 2.5], { al: ['', 'd'].concat(ep ? ['d'] : [], ['d', 'd']) })];
  }
  function deliberation(C) {
    const l = [(C.sans ? 'Le conseil municipal' : 'Le conseil d’administration du ' + (C.p.auteur || C.ccas)) + ',', 'Vu le code de l’action sociale et des familles, notamment ses articles L. 123-5 et R. 123-1 ;', 'Vu le rapport d’analyse des besoins sociaux présenté en séance ;', 'Après en avoir délibéré,', 'PREND ACTE de la présentation du rapport d’analyse des besoins sociaux ' + F.lieu.de(C.T.nom) + ' ;',
      'DÉCIDE de retenir comme orientations de travail les sujets suivants : ' + (C.p.relu && C.v.enjeux.length ? C.v.enjeux.map((e) => e.titre.charAt(0).toLowerCase() + e.titre.slice(1)).join(' ; ') : '[à compléter]') + ' ;', 'DEMANDE que des analyses complémentaires thématiques soient présentées lors des prochains débats d’orientation budgétaire.'];
    return l.map((x) => para(x, { ap: 8 }));
  }
  const h1 = (s, pb = true) => new (X().Paragraph)({ heading: 'Heading1', pageBreakBefore: pb, spacing: { after: 160 }, children: [run(s, { t: 16, g: 1, c: BLEU })] });
  const h2 = (s, id) => new (X().Paragraph)({ heading: 'Heading2', keepNext: true, spacing: { before: 220, after: 110 }, children: id ? [new (X().Bookmark)({ id, children: [run(s, { t: 13, g: 1, c: BLEU })] })] : [run(s, { t: 13, g: 1, c: BLEU })] });
  async function appui(C) {
    const a = C.ap, ax = C.T.f.ax || {}, out = []; if (!a) return out;
    out.push(para('L’appui ' + (/^Département/.test(a.organisme) ? 'du ' : 'de ') + a.organisme + (a.offre ? ' · ' + a.offre : ''), { t: 13, g: 1, c: BLEU, av: 14 }));
    for (const [t, l] of [['Dans la commune', ax.commune], ['Dans l’intercommunalité', ax.epci], ['Partout dans le département', a.actions_departement]]) if (l && l.length) out.push(para(t, { g: 1, ap: 3 }), ...puces(l.slice(0, 8).map((x) => x.titre + (x.detail ? ' : ' + x.detail : '')), { t: 10, ap: 3 }));
    if (a.note_actions) out.push(para(a.note_actions, { t: 9, i: 1, c: GRIS }));
    if (a.accompagnement) out.push(para(a.titre_accompagnement || 'Comment utiliser ce kit', { g: 1, ap: 3 }), ...puces(a.accompagnement, { t: 10, ap: 3 }));
    if (a.contact) out.push(para(a.contact, { t: 10, i: 1 }));
    return out;
  }
  async function rapport(C) {
    const T = C.T, P = A.D.P, S = [], date = new Date().toLocaleDateString('fr-FR');
    S.push(...await couverture(C, 'ANALYSE DES BESOINS SOCIAUX', 'Comprendre les besoins, en parler, choisir ensemble', [C.p.auteur, 'Rapport pour le ' + C.conseil + ' · mandat 2026-2032', 'Données publiques préparées le ' + new Date(P.date + 'T12:00').toLocaleDateString('fr-FR') + ' · document produit le ' + date, C.mention], true));
    S.push(...await titrePage(C, 'services', 'Mode d’emploi', 'Lire ce rapport en trois minutes'), para('Ce rapport décrit la population ' + F.lieu.de(T.nom) + ' et ses besoins. Il sert de point de départ : les habitants, les élus et les partenaires disent ensuite ce que les chiffres ne montrent pas.', { ap: 8 }));
    const bl = [['loupe', 'L’essentiel', 'Les chiffres clés, les dix thèmes et les sujets à débattre.'], ['demo', 'Une page par thème', 'Trois chiffres, une carte, des phrases simples et des questions.'], ['crayon', 'Les chiffres locaux', 'Ce que la commune et ses partenaires ont ajouté, marqué « donnée locale ».'], ['piste', 'Des pistes', 'Des idées à discuter, jamais des conclusions.'], ['partenaires', 'Les partenaires', 'Qui associer.'], ['carte', 'Les annexes', 'Tous les tableaux, les définitions, les sources et le projet de délibération.']], rb = [];
    for (let k = 0; k < bl.length; k += 2) rb.push((await Promise.all(bl.slice(k, k + 2).map(async (b) => [cell([para([await ico(b[0], .9)], { ap: 0 })], { w: 1.4 }), cell([para(b[1], { t: 11.5, g: 1, c: BLEU, ap: 2 }), para(b[2], { t: 10, ap: 6 })], { w: 7.1 })]))).flat());
    S.push(table(rb, [1.4, 7.1, 1.4, 7.1]), para('Les repères utilisés', { t: 13, g: 1, c: BLEU, av: 12, ap: 5 }));
    const ex = { fort: 'Au moins un chiffre s’écarte nettement ' + A.D.rep('du département', 'de la moyenne nationale') + ', dans le sens du besoin.', surveiller: 'Un seul chiffre s’écarte un peu.', peu: 'Trop peu de personnes concernées : la connaissance du terrain prime.', proche: 'Pas d’écart notable.', favorable: 'Plusieurs chiffres sont meilleurs que ' + A.D.rep('dans le département', 'en France') + '.' };
    S.push(table(Object.entries(A.STATUTS).map(([k, s]) => [cell([para(s[2], { t: 13, g: 1, c: s[1].slice(1), ap: 0 })], { w: 1 }), cell([para(s[0], { g: 1, ap: 0 })], { w: 5.4 }), cell([para(ex[k], { t: 10, ap: 0 })], { w: 10.6 })]), [1, 5.4, 10.6]), para('', { ap: 6 }));
    S.push(...await encadre('Trois précautions de lecture', ['Un écart est un signal à examiner avec les partenaires, pas une conclusion.', '« n.d. » veut dire « non disponible ». Ce n’est ni un zéro ni un oubli : la raison est toujours donnée.', 'Aucune personne ne peut être reconnue : toutes les données sont des totaux.'], 'loupe'));
    S.push(...await coupOeil(C), ...puces(C.p.resume.slice(0, 5)), ...await dixThemes(C), ...await sujets(C));
    for (const t of T.themes) S.push(...await pageTheme(C, t));
    if (C.v.questionnaire.length || C.p.quartiers.length) {
      S.push(...await titrePage(C, 'crayon', 'Donnée locale', 'Ce que la commune a recueilli'));
      if (C.v.questionnaire.length) S.push(para('Les réponses au questionnaire', { t: 13, g: 1, c: TURQF }), para([await image(V.questionnaire(C.v.questionnaire), 17, { res: 1500, maxH: 19, alt: 'Réponses au questionnaire' })]), para('Un questionnaire dit ce que pensent ceux qui ont répondu, pas l’ensemble des habitants.', { t: 9, c: GRIS }));
      if (C.p.quartiers.length) S.push(para('Des chiffres par quartier', { t: 13, g: 1, c: TURQF, av: 10 }), grille(['Quartier', 'Chiffre', 'Valeur'], C.p.quartiers.map((q) => [q.quartier, q.indicateur, { s: (q.valeur > 0 && q.valeur < 5 && !/%|€/.test(q.unite) ? 'moins de 5' : F.nombre(q.valeur, Number.isInteger(q.valeur) ? 0 : 1)) + (q.unite ? ' ' + q.unite : ''), g: 1 }]), [5, 8, 4], { al: ['', '', 'd'] }));
    }
    S.push(...await titrePage(C, 'piste', 'Et maintenant ?', 'Des pistes à discuter', { ancre: 'pistes' }));
    for (const x of C.v.enjeux.filter((y) => y.piste)) { const b = { bottom: trait(LIGNE, 4) }; S.push(table([[cell([para([await ico(x.theme, 1)], { ap: 0 })], { w: 1.5, b, mt: 100, mb: 100 }), cell([para((T.themes.find((t) => t.code === x.theme) || {}).nom, { t: 11, g: 1, c: BLEU, ap: 2 }), para(x.piste, { t: 10, ap: 0 })], { w: 11, b, mt: 100, mb: 100 }), cell([para('Priorité pour le ' + C.ccas, { t: 9, g: 1, c: GRIS, ap: 2 }), para('☐ forte  ☐ moyenne  ☐ faible', { t: 8.5, ap: 0 })], { w: 4.5, b, mt: 100, mb: 100 })]], [1.5, 11, 4.5])); }
    S.push(para('Les prochaines étapes', { t: 13, g: 1, c: BLEU, av: 16, ap: 8 }), para([await image(V.frise(ETAPES(C)), 17, { res: 1700, alt: 'Calendrier de l’analyse' })]));
    S.push(...await titrePage(C, 'partenaires', 'Construire ensemble', 'Les partenaires à associer'), para('Le diagnostic se construit avec les acteurs de la prévention et du développement social (code de l’action sociale et des familles, article R. 123-1).', { ap: 8 }), ...puces(C.p.partenaires, { t: 10, ap: 4 }), ...await appui(C));
    // annexes
    S.push(...await titrePage(C, 'loupe', 'Annexes', 'Annexe A. Tous les chiffres, thème par thème', { ancre: 'annexes' }), para('La colonne « Lecture » compare le territoire ' + A.D.rep('au département', 'à la France') + ', dans le sens du besoin : « écart marqué » au-delà de 25 % d’écart, « écart modéré » entre 10 et 25 % (en points pour les évolutions). Les effectifs inférieurs à 20 ne sont pas comparés. « Contexte » : chiffre descriptif, sans jugement.', { t: 9.5, c: GRIS }));
    for (const t of T.themes) { S.push(h2(t.long, 'annexe_' + t.code), ...tableauTheme(C, t.code)); if (t.nt.length) S.push(para('Pourquoi « n.d. » (non disponible) ?', { t: 9, g: 1, av: 6, ap: 2, kn: true }), ...puces(t.nt, { t: 8.5, ap: 2 })); for (const [ti, l] of t.x) S.push(para(ti, { t: 10, g: 1, c: BLEU, av: 8, ap: 3, kn: true }), ...puces(l, { t: 9.5, ap: 2 })); }
    S.push(h1('Annexe B. Équipements et services de proximité'), grille(['Équipement', T.interco ? 'Interco.' : 'Commune'].concat(T.epci ? ['Interco.'] : [], [T.sansDep ? 'Ensemble' : T.dep.nom]), T.equipements.map((x) => [x.libelle, { s: F.nombre(x.COM), g: 1 }].concat(T.epci ? [F.nombre(x.EPCI)] : [], [F.nombre(x.DEP)])), T.epci ? [8.5, 2.6, 2.6, 3.3] : [10, 3.3, 3.7], { al: ['', 'd', 'd', 'd'], t: 8.5 }), para('Source : Insee, base permanente des équipements ' + (P.mil.bpe || '') + '.', { t: 9, c: GRIS, av: 4 }));
    S.push(h1('Annexe C. Cadre légal, méthode et sources'), para('Produit avec ABS autonome v@@VERSION@@ le ' + date + ' à partir des données publiques préparées le ' + new Date(P.date + 'T12:00').toLocaleDateString('fr-FR') + '.', { t: 9, c: GRIS, i: 1 }), ...puces(['Chaque centre communal ou intercommunal d’action sociale produit une analyse des besoins sociaux de toute la population de son territoire (code de l’action sociale et des familles, article R. 123-1).', 'Le rapport est présenté au conseil d’administration au cours de l’année civile qui suit le renouvellement général des conseils municipaux : pour le mandat ouvert en mars 2026, au plus tard le 31 décembre 2027.', 'Un CCAS est obligatoire dans toute commune de 1 500 habitants et plus (article L. 123-4).', 'Les phrases de ce document viennent de règles de calcul écrites, identiques pour toutes les communes. Aucune intelligence artificielle n’est utilisée.', 'Les chiffres marqués « donnée locale » ont été fournis par la commune ou ses partenaires. Un total de 1 à 4 personnes est écrit « moins de 5 ».', 'Les données publiques peuvent évoluer : vérifier s’il existe une version plus récente avant la présentation.'], { t: 10 }));
    S.push(...puces(Object.values(P.sources).map((s) => s[0] + ' — ' + s[1]), { t: 8.5, ap: 1 }));
    S.push(h1('Annexe D. Définitions des indicateurs'), grille(['Indicateur', 'Définition', 'Source'], T.inds.map((i) => [i.libelle, i.definition, (P.sources[i.source] || [''])[0] + ', ' + i.millesime]), [4.5, 8, 4.5], { t: 8 }));
    S.push(h1('Annexe E. Ce qu’il reste à compléter'), para('En gras : indispensable pour que l’analyse soit conforme et présentable au conseil d’administration.', { i: 1 }), grille(['', 'À faire', 'Qui', 'Pourquoi'], T.f.ac.map((x) => ['☐', { s: x[1], g: x[0] === 1 }, x[2], x[3]]), [.8, 8.2, 3.2, 4.8], { t: 8.5 }));
    S.push(h1('Annexe F. Projet de délibération du conseil d’administration'), ...deliberation(C));
    return fabriquer([{ contenu: S }], 'Analyse des besoins sociaux · ' + T.nom + ' · produit avec ABS autonome' + (C.p.relu ? '' : ' · version de travail'));
  }
  async function synthese(C) {
    const T = C.T, D = X().AlignmentType, en = C.v.enjeux, S = [table([[cell([para('ANALYSE DES BESOINS SOCIAUX · SYNTHÈSE POUR LES ÉLUS', { t: 9.5, g: 1, c: TURQF, ap: 0 }), para(T.nom, { t: T.nom.length < 24 ? 25 : 18, g: 1, c: BLEU, ap: 0 })], { w: 13, ml: 0 }), cell([para(C.logo ? [logoRun(C.logo, 3, 1.6)] : '', { al: D.RIGHT, ap: 0 })], { w: 4, mr: 0 })]], [13, 4]), para([await image(A.ILLUSTRATION, 11.5, { res: 1700, alt: 'Dessin : un village et ses habitants' })], { al: D.CENTER, ap: 6, bas: 12 }), para('', { ap: 2, li: 200 })];
    S.push(...await coupOeil(C, false), para('Ce qu’il faut retenir', { t: 13, g: 1, c: BLEU, av: 2, ap: 5 }));
    const loc = C.p.rubriques.length ? A.LOCAL.signaux(C.p.rubriques).slice(0, 1).flatMap((x) => A.LOCAL.phrases(T, x.r).slice(0, 1).map((s) => 'Donnée locale. ' + s)) : [];
    S.push(...puces((en.length ? C.p.resume.slice(0, 1).concat(['Sujets à examiner : ' + en.slice(0, 5).map((x) => T.themes.find((t) => t.code === x.theme).nom.toLowerCase()).join(' ; ') + '.'], en.slice(0, 2 - loc.length).map((x) => x.constats[0]).filter(Boolean)) : C.p.resume.slice(0, 4 - loc.length)).concat(loc), { t: 10, ap: 4 }));
    S.push(para('Les sujets à mettre en débat', { t: 14, g: 1, c: BLEU, ap: 6, pb: true }));
    if (en.length) for (let k = 0; k < Math.min(5, en.length); k++) { const b = { bottom: trait(LIGNE, 4) }; S.push(table([[cell([para([await ico(en[k].theme, .85)], { ap: 0 })], { w: 1.4, b, mt: 80, mb: 70 }), cell([para(k + 1 + '. ' + en[k].titre, { t: 11.5, g: 1, c: BLEU, ap: 2 })].concat(en[k].questions[0] ? [para(en[k].questions[0], { t: 9.5, i: 1, ap: 0 })] : []), { w: 15.6, b, mt: 80, mb: 70 })]], [1.4, 15.6])); } else S.push(para(T.f.se, { t: 10 }));
    const th = en.length ? en[0].theme : 'demo', m = carteSvg(C, th, 330), pi = en.map((x) => x.piste).filter(Boolean).slice(0, 3);
    S.push(para('', { ap: 8 }), table([[cell(pi.length ? [para('Des pistes à discuter', { t: 13, g: 1, c: BLEU, ap: 6 })].concat(puces(pi, { t: 9.5, ap: 6 })) : [para('Dix thèmes à parcourir ensemble', { t: 13, g: 1, c: BLEU, ap: 6 })].concat(puces(T.themes.map((t) => t.nom + ' : ' + A.STATUTS[t.s][0].toLowerCase()), { t: 9.5, ap: 3 })), { w: 8.8, ml: 0 }), cell([para(m ? [await image(m, 7.7, { maxH: 8.6, alt: 'Carte : ' + A.K.titre(th) })] : '', { al: D.RIGHT, ap: 0 })], { w: 8.2, mr: 0 })]], [8.8, 8.2]));
    S.push(para('Et maintenant ?', { t: 13, g: 1, c: BLEU, av: 10, ap: 6 }), para([await image(V.frise(ETAPES(C).map(([a, b]) => [a, b, ''])), 16, { res: 1600, alt: 'Étapes' })], { ap: 4 }), para('Sources : Insee, CNAF, DREES, ARS, DARES, FINESS, Annuaire Santé, SSMSI, ADEME, LOVAC, DGFiP, data·inclusion, Éducation nationale. Données regroupées ; aucune donnée personnelle. ' + (C.p.relu ? '' : 'Version de travail. ') + (C.mention ? C.mention + '.' : ''), { t: 7.5, c: GRIS, ap: 0 }));
    return fabriquer([{ contenu: S, haut: 1.2 }], 'Analyse des besoins sociaux · ' + T.nom + ' · synthèse');
  }
  async function concertation(C) {
    const T = C.T, en = C.v.enjeux.map((x) => x.theme), S = await couverture(C, 'CAHIER DE CONCERTATION', 'Parlons ensemble des besoins de nos habitants', ['Pour animer une rencontre avec les habitants, les associations et les partenaires', 'Tout est prêt à imprimer : déroulé, fiches par thème, vote, entretiens et questionnaire.', C.mention], false);
    S.push(...await titrePage(C, 'calendrier', 'Animer la rencontre', 'Une réunion d’une heure trente, clés en main'), para([await image(V.frise([['10 min', 'Accueillir', 'Rappeler le but et les règles : on parle de situations, jamais de personnes.'], ['15 min', 'Découvrir', 'Lire ensemble la page « d’un coup d’œil ».'], ['40 min', 'Débattre', 'Un groupe par fiche thématique : 15 à 20 minutes chacune.'], ['15 min', 'Choisir', 'Chacun place trois gommettes sur ses priorités.'], ['10 min', 'Conclure', 'Relire les idées et dire ce qui va suivre.']]), 17, { res: 1700, alt: 'Déroulé de la séance' })], { ap: 16 }));
    S.push(table([[cell([para('À préparer', { t: 12, g: 1, c: BLEU })].concat(puces(['Imprimer la page « d’un coup d’œil » en A3 et l’afficher.', 'Imprimer les fiches choisies : trois ou quatre suffisent.', 'Des feutres et trois gommettes par personne.', 'Un animateur, et un rapporteur par table.', 'Inviter en priorité les partenaires de la page « Qui inviter ».'], { t: 10 })), { w: 8.5, ml: 0 }), cell([para('Les règles du jeu', { t: 12, g: 1, c: BLEU })].concat(puces(['On parle de situations, jamais d’une personne que l’on pourrait reconnaître.', 'Les chiffres ouvrent la discussion : ils peuvent être contredits par le terrain.', 'Chacun s’exprime, les désaccords sont notés.', 'Les idées sont restituées aux participants.'], { t: 10 })), { w: 8.5 })]], [8.5, 8.5]), para('', { ap: 10 }), ...await encadre('Par quelles fiches commencer ?', en.length ? en.map((c) => T.themes.find((t) => t.code === c).nom + ' : ' + C.v.message(c)) : ['Aucun écart net ne ressort des données : choisissez avec les partenaires les thèmes qui les préoccupent.'], 'piste'));
    S.push(...await coupOeil(C), ...await dixThemes(C));
    for (const c of en.concat(T.themes.map((t) => t.code).filter((x) => !en.includes(x)))) {
      const t = T.themes.find((x) => x.code === c), nd = t.ng.length > 0, qs = C.v.questions(c).slice(0, 2), ha = 285 - 45 * nd - 18 * (C.v.message(c).length > 58) - 18 * t.u.some((x) => x[1].length > 42) - 14 * qs.filter((x) => x.length > 88).length, b = { top: trait(TURQ, 18), left: trait(LIGNE, 4), right: trait(LIGNE, 4), bottom: trait(LIGNE, 4) }, loc = C.v.phrasesLocales(c).slice(0, 2);
      S.push(...await titrePage(C, c, 'Fiche à débattre · ' + t.nom, C.v.message(c), { statut: A.STATUTS[t.s], ancre: 'theme_' + c }), ...(t.u.length ? tuiles(t.u, Math.max(2, t.u.length), 17) : []), ...await visuels(C, c, Math.max(190, ha - 45 * (loc.length > 0))), ...(loc.length ? [para('Donnée locale', { t: 10, g: 1, c: TURQF, av: 6, ap: 2 }), ...puces(loc, { t: 9.5, ap: 2 })] : []), para('', { ap: 2, li: 160 }), ...await encadre('Les questions', qs, 'question', TURQ, 10));
      S.push(table([['Ce que nous observons', 'Ce qui existe déjà', 'Ce que nous pourrions faire'].map((x) => cell([para(x, { t: 10.5, g: 1, c: BLEU, ap: 0 })].concat(lignes(loc.length ? 5 : 6, 18)), { w: 5.66, b, mb: 100 }))], [5.66, 5.66, 5.66]), para('Pour notre groupe, ce sujet est :   ☐ une priorité    ☐ important    ☐ à suivre        Gommettes : ______', { t: 10, g: 1, av: 5, ap: 0 }));
    }
    const bb = { bottom: trait(LIGNE, 6), left: trait(LIGNE, 4), right: trait(LIGNE, 4) };
    S.push(...await titrePage(C, 'piste', 'En fin de rencontre', 'Nos priorités'), para('Compter les gommettes, puis écrire avec les participants les trois priorités retenues.', { ap: 8 }), table([['', 'La priorité', 'Une première action possible', 'Qui peut agir ?'].map((x, k) => cell([para(x, { g: 1, c: BLEU, ap: 0 })], { w: [1.2, 5.6, 5.6, 4.6][k], b: { bottom: trait(TURQ, 18) } }))].concat([1, 2, 3].map((n) => [1.2, 5.6, 5.6, 4.6].map((w, k) => cell(k ? lignes(5, 18) : [para(n, { t: 20, g: 1, c: TURQF })], { w, b: bb, mb: 120 })))), [1.2, 5.6, 5.6, 4.6]));
    S.push(...await titrePage(C, 'partenaires', 'Préparer', 'Qui inviter ?'), table([['', 'Partenaire', 'Contact', 'Présence confirmée'].map((x, k) => cell([para(x, { t: 10, g: 1, c: BLEU, ap: 0 })], { w: [.8, 8.9, 3.4, 3.9][k], b: { bottom: trait(TURQ, 18) } }))].concat(C.p.partenaires.map((x) => { const [a, ...r] = x.split(' : '), b = { bottom: trait(LIGNE, 4) }; return [cell([para('☐', { ap: 0 })], { w: .8, b }), cell([para(a, { t: 10, g: 1, ap: 1 })].concat(r.length ? [para(r.join(' : '), { t: 9, c: GRIS, ap: 0 })] : []), { w: 8.9, b }), cell([], { w: 3.4, b }), cell([], { w: 3.9, b })]; })), [.8, 8.9, 3.4, 3.9], { entete: true }));
    S.push(...await titrePage(C, 'question', 'Écouter', 'Guide d’entretien avec un partenaire'), para('Structure : __________________________     Date : ____________     Mené par : ________________', { t: 10, ap: 8 }));
    for (const q of ['Votre structure et son public dans la commune : combien de personnes, quelle évolution depuis trois ans ?', 'Quelles difficultés rencontrez-vous le plus souvent ?', 'Quels besoins restent sans réponse aujourd’hui, et pourquoi ?', 'Qu’est-ce qui fonctionne bien et devrait être gardé ou étendu ?', 'Que pourrions-nous mieux faire ensemble ?']) S.push(table([[cell([para(q, { t: 11, g: 1, c: BLEU, ap: 0 })].concat(lignes(3, 16)), { w: 17, mb: 80, b: { left: trait(TURQ, 24) }, ml: 160 })]], [17]), para('', { ap: 4 }));
    S.push(...await titrePage(C, 'crayon', 'Écouter', 'Votre avis compte : questionnaire pour les habitants'), para('Cinq questions, deux minutes. Ce questionnaire est anonyme : n’écrivez ni nom, ni adresse, ni information sur votre santé.', { g: 1, ap: 8 }));
    [['Depuis un an, avez-vous renoncé à une démarche, à des soins ou à une aide ?', '☐ non      ☐ oui, à une démarche      ☐ oui, à des soins      ☐ oui, à une aide', 2], ['En cas de difficulté, savez-vous à qui vous adresser ?', '☐ oui      ☐ pas vraiment      ☐ non', 0], ['Quels services vous manquent près de chez vous ?', '', 3], ['Vous sentez-vous seul ou seule ?', '☐ jamais      ☐ parfois      ☐ souvent', 0], ['Une idée pour mieux vivre ' + F.lieu.a(T.nom) + ' ?', '', 3]].forEach(([q, c, n], k) => S.push(table([[cell([para(k + 1, { t: 18, g: 1, c: TURQF })], { w: 1.2 }), cell([para(q, { t: 11.5, g: 1, c: BLEU, ap: 3 })].concat(c ? [para(c, { t: 11, ap: 2 })] : [], lignes(n, 19)), { w: 15.8, mb: 120 })]], [1.2, 15.8])));
    S.push(para('Merci. À déposer à la mairie ou au ' + C.ccas + '. Les réponses peuvent ensuite être saisies dans ABS autonome.', { g: 1, c: TURQF, av: 8 }));
    return fabriquer([{ contenu: S, haut: 1.4 }], 'Cahier de concertation · ' + T.nom);
  }
  async function completer(C) {
    const T = C.T, faits = C.p.rubriques.length, S = await titrePage(C, 'crayon', 'À compléter · ' + T.nom, 'Ce que seuls le ' + C.ccas + ' et ses partenaires savent', { saut: false });
    S.push(...tuiles([[F.nombre(T.inds.filter((i) => i.valeurs.COM !== null).length), 'chiffres publics déjà prêts', A.D.rep('comparés au département et à la France', 'comparés à la France')], [F.nombre(faits), 'chiffres locaux ajoutés', faits ? 'saisis dans l’outil' : 'à saisir dans l’outil, étape 3'], ['31/12/2027', 'date limite', 'présentation au conseil d’administration']], 3));
    for (const [n, ti, ic] of [[1, 'Indispensable', 'calendrier'], [2, 'Utile pour enrichir', 'loupe'], [3, 'Pour aller plus loin', 'piste']]) { const l = T.f.ac.filter((x) => x[0] === n); if (l.length) S.push(para([await ico(ic, .6), run('   ' + ti, { t: 13, g: 1, c: BLEU })], { av: 10, ap: 5, kn: true }), grille(['', 'À faire', 'Qui', 'Pourquoi'], l.map((x) => ['☐', { s: x[1], g: n === 1 }, x[2], x[3]]), [.8, 8.2, 3.2, 4.8], { t: 9 })); }
    S.push(h1('Les chiffres d’activité à réunir'), para('Uniquement des totaux par année. Jamais de liste de personnes.', { t: 10 }));
    const a = C.annee, ans = [a - 2, a - 1, a].map(String); S.push(grille(['Chiffre'].concat(ans), A.RUBRIQUES.map((r) => { const x = C.p.rubriques.find((y) => y.id === r.id); return [r.libelle].concat(ans.map((y) => (x && x.valeurs[y] !== undefined ? A.LOCAL.montrer(r, x.valeurs[y]) : ''))); }), [9.5, 2.5, 2.5, 2.5], { al: ['', 'd', 'd', 'd'], t: 9 }));
    return fabriquer([{ contenu: S, haut: 1.5 }], 'À compléter · ' + T.nom);
  }
  A.WORD = { contexte, rapport, synthese, concertation, completer };
})(globalThis.ABS = globalThis.ABS || {});
