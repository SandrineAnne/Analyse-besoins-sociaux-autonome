/* Graphiques et tableaux dessinés en SVG : mêmes dessins que la skill (visuels.py). Texte toujours échappé. */
(function (A) {
  'use strict';
  const F = A.F, NUIT = '#0B2545', ROUGE = '#C1121C', JAUNE = '#FFC533', AMBRE = '#E39B00', PIN = '#1F6F5C', TXT = '#17202A', GRIS = '#56616D', LIGNE = '#D9DDE2';
  const BARRES = { COM: ROUGE, EPCI: '#4F6B8A', DEP: '#9DA8B4', FR: '#CDD3DA' };
  const e = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const n1 = (x) => x.toFixed(1);
  const LARG = { i: .25, l: .25, j: .25, t: .3, f: .3, r: .36, ' ': .28, '\u202f': .15, '\u00a0': .28, '’': .2, ',': .28, '.': .28, m: .85, w: .75, M: .85, '%': .9, '€': .6, '+': .6, '-': .36 };
  function largeurTexte(s, t, gras) { let n = 0; for (const c of String(s)) n += LARG[c] ?? (c !== c.toLowerCase() ? .68 : .56); return n * t * (gras ? 1.06 : 1); }
  /** Espaces insécables devant la ponctuation haute et dans les guillemets. */
  const lier = (s) => String(s ?? '').replace(/« /g, '«\u00a0').replace(/ ([»?!:;%€])/g, '\u00a0$1');
  function couper(s, t, larg, gras, maxi = 9) {
    const out = []; let cur = '';
    for (const m of lier(s).split(' ')) { if (cur && largeurTexte(cur + ' ' + m, t, gras) > larg) { out.push(cur); cur = m; } else cur = (cur + ' ' + m).trim(); }
    out.push(cur); return out.slice(0, maxi);
  }
  const t = (x, y, s, taille = 14, coul = TXT, gras = false, ancre = 'start') => `<text x="${n1(x)}" y="${n1(y)}" font-size="${taille}" fill="${coul}"${gras ? ' font-weight="700"' : ''}${ancre === 'start' ? '' : ` text-anchor="${ancre}"`}>${e(s)}</text>`;
  const svg = (w, h, corps, etiq) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${Math.round(w)} ${Math.round(h)}" width="${Math.round(w)}" height="${Math.round(h)}" font-family="Arial, 'Liberation Sans', Helvetica, sans-serif" role="img" aria-label="${e(etiq)}">${corps}</svg>`;
  const trait = (c) => `fill="none" stroke="${c}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"`;
  /** Pictogramme : styles portés par les attributs pour rester identique une fois converti en image. */
  function icone(nom, taille = 48, a = NUIT, b = AMBRE) {
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="${taille}" height="${taille}" aria-hidden="true">${(A.ICONES[nom] || '').replace(/class="A"/g, trait(a)).replace(/class="B"/g, trait(b))}</svg>`;
  }
  const TITRES = { defm_abc: 'Inscrits à France Travail (pour 100 personnes de 15-64 ans)', vif: 'Violences intrafamiliales enregistrées (pour 1 000 habitants)', accueil_jeune_enfant: 'Places d’accueil pour 100 enfants de moins de 3 ans', vacance_2ans: 'Logements privés vides depuis plus de 2 ans',
    alloc_qf400: 'Allocataires CAF à très bas revenus', dpe_fg: 'Diagnostics énergétiques classés F ou G', aeeh: 'Habitants couverts par l’allocation enfant handicapé', aah: 'Habitants couverts par l’allocation adulte handicapé', ips_ecoles: 'Indice social moyen des écoles publiques', sans_diplome: 'Personnes sans diplôme (15 ans ou plus, sorties de l’école)' };
  function ajuster(nom, larg, taille, repli) { for (const x of [taille, taille - 1.5, taille - 3]) if (largeurTexte(nom, x, true) <= larg) return [nom, x]; return [repli, taille]; }
  function comparateur(T, inds, largeur = 370) {
    const noms = [['COM', T.nom]].concat(T.epci ? [['EPCI', 'Interco.']] : [], T.sansDep ? [['FR', 'France']] : [['DEP', T.dep.nom], ['FR', 'France']]);
    let y = 2; const p = [], g = 112;
    for (const i of inds) {
      const lib = TITRES[i.id] || i.libelle + ((i.unite.startsWith('%') && i.unite.length < 3) || i.type === 'indice' ? '' : ` (${i.unite})`);
      for (const l of couper(lib, 15, largeur - 4, true, 3)) { y += 18; p.push(t(0, y, l, 15, TXT, true)); }
      y += 8;
      const vals = noms.map(([n]) => i.valeurs[n]), ref = vals.filter((v) => v !== null && v !== undefined);
      const neg = Math.min(0, ...ref), et = Math.max(0, ...ref) - neg || 1, etiq = Math.max(...ref.map((v) => largeurTexte(F.valeurCourte(i, v), 14, true)), 0) + 14;
      const dispo = largeur - g - etiq - (neg < 0 ? etiq : 0), x0 = g + (neg < 0 ? etiq : 0) + (-neg / et) * dispo;
      noms.forEach(([n, nom], k) => {
        const v = vals[k], [nm, tl] = ajuster(nom, g - 10, 14, n === 'COM' ? (T.interco ? 'Interco.' : 'Commune') : 'Départ.');
        p.push(t(g - 8, y + 17, nm, tl, n === 'COM' ? TXT : GRIS, n === 'COM', 'end'));
        if (v === null || v === undefined) p.push(t(x0 + 6, y + 17, 'n.d.', 14, GRIS));
        else {
          const w = Math.max(2, Math.abs(v) / et * dispo), x = v >= 0 ? x0 : x0 - w;
          p.push(`<rect x="${n1(x)}" y="${y + 2}" width="${n1(w)}" height="19" rx="1.5" fill="${BARRES[n]}"/>`, t(v >= 0 ? x + w + 6 : x - 6, y + 17, F.valeurCourte(i, v), 14, n === 'COM' ? ROUGE : GRIS, n === 'COM', v >= 0 ? 'start' : 'end'));
        }
        y += 24;
      });
      p.push(`<path d="M${n1(x0)} ${y - 24 * noms.length}v${24 * noms.length - 1}" stroke="${GRIS}" stroke-width="1.5"/>`); y += 14;
    }
    return svg(largeur, y, p.join(''), 'Comparaison avec les autres territoires. ' + inds.map((i) => i.libelle + ' : ' + noms.map(([n, nom], k) => nom + ' ' + F.valeurCourte(i, i.valeurs[n])).join(', ')).join('. '));
  }
  const AGES = [[JAUNE, 'moins de 20 ans'], [NUIT, 'de 20 à 64 ans'], ['#3A8B84', 'de 65 à 79 ans'], ['#E4713C', '80 ans ou plus']];
  const silhouette = (c, canne) => `<circle cx="12" cy="9" r="8.5" fill="${c}"/><path d="M0 40c0-12 4.5-20 12-20s12 8 12 20l-5 2v20H5V42z" fill="${c}"/>${canne ? `<path d="M29 36v26M29 36c0-4-4-4-4 0" fill="none" stroke="${GRIS}" stroke-width="2.5" stroke-linecap="round"/>` : ''}`;
  function centHabitants(T) {
    const parts = T.f.ag; if (!parts || parts.some((v) => v === null)) return null;
    const n = parts.map(Math.floor), reste = 100 - n.reduce((a, b) => a + b, 0);
    parts.map((v, k) => k).sort((a, b) => (n[a] - parts[a]) - (n[b] - parts[b])).slice(0, Math.max(0, reste)).forEach((k) => { n[k] += 1; });
    const p = []; let k = 0;
    n.forEach((q, c) => { for (let z = 0; z < q && k < 100; z++, k++) { const x = 14 + (k % 25) * 47, y = 8 + Math.floor(k / 25) * 78, s = c === 0 ? .74 : 1; p.push(`<g transform="translate(${n1(x + (s === 1 ? 0 : 3))} ${n1(y + (s === 1 ? 0 : 16))}) scale(${s})">${silhouette(AGES[c][0], c === 3)}</g>`); } });
    const y = 346; let x = 10;
    AGES.forEach(([c, l], i) => { p.push(`<circle cx="${x + 10}" cy="${y - 7}" r="10" fill="${c}"/>`, t(x + 28, y, n[i], 25, TXT, true), t(x + 34 + 16 * String(n[i]).length, y, l, 22, GRIS)); x += 300; });
    return svg(1200, y + 14, p.join(''), 'Sur 100 habitants : ' + n.map((q, i) => q + ' ' + AGES[i][1]).join(', '));
  }
  const pastille = (x, y, plein, r) => plein ? `<circle cx="${x}" cy="${y}" r="${r}" fill="${NUIT}"/><path d="M${x - 4.5} ${y + .5}l3.5 3.5 6-7" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>` : `<circle cx="${x}" cy="${y}" r="${r - 1}" fill="#fff" stroke="#A9B2C1" stroke-width="2"/>`;
  const OFFRE = { services: ['A128', 'D506', 'D508', 'A122', 'A206', 'A207', 'A208', 'A126'], enfance: ['D502', 'D509', 'D504', 'D503', 'D505', 'D115'], age: ['D401', 'D402', 'D403'], handicap: ['D603', 'D604', 'D605', 'D606', 'D602', 'D601'], sante: ['D265', 'D281', 'D279', 'D277', 'D307', 'D113'], insertion: ['A122', 'D703', 'D710'] };
  const OFFRE_NOMS = { D401: 'Hébergement pour personnes âgées', D402: 'Soins à domicile pour personnes âgées', D403: 'Aide à domicile pour personnes âgées', D603: 'Hébergement et accueil d’adultes', D604: 'Services d’aide pour adultes', D605: 'Travail protégé (ESAT)', D606: 'Soins à domicile pour adultes', D601: 'Hébergement d’enfants', D602: 'Services à domicile pour enfants', A122: 'France Travail', D703: 'Hébergement et réinsertion', D710: 'Autre hébergement social', D502: 'Crèche ou halte-garderie', D505: 'Accueil de loisirs', D115: 'Protection maternelle et infantile', A126: 'Point d’accès au droit' };
  function tableau(titre, entetes, lignes, source, largeur, cols) {
    const p = [t(0, 18, titre, 15, TXT, true)]; cols.forEach(([x, a], k) => { if (entetes[k]) p.push(t(x, 42, entetes[k], 12.5, k ? GRIS : NUIT, true, a)); });
    let y = 50, fin = 0; const ll = Math.min(...cols.map((c) => c[0])) - 44;
    for (const [lib, cells] of lignes) {
      const ls = couper(lib, 14, ll, false, 2), h = 15 + 17 * ls.length;
      p.push(`<path d="M0 ${y}h${largeur}" stroke="${LIGNE}"/>`); ls.forEach((l, k) => p.push(t(0, y + 21 + 17 * k, l, 14, TXT))); cells.forEach((c) => p.push(c(y + h / 2))); y += h;
    }
    couper(source, 11, largeur, false, 2).forEach((l, k) => { p.push(t(0, y + 15 + 13 * k, l, 11, GRIS)); fin = y + 15 + 13 * k; });
    return svg(largeur, fin + 6, p.join(''), titre);
  }
  function offre(T, theme, largeur = 370) {
    const eq = (OFFRE[theme] || []).map((c) => T.equipements.find((x) => x.id === c)).filter(Boolean); if (!eq.length) return null;
    const c1 = largeur - (T.epci ? 108 : 34), c2 = largeur - 34;
    const cell = (x, n, fort) => (y) => pastille(Math.floor(x - 12), Math.floor(y), n > 0, 9) + t(x + 4, y + 5, F.nombre(n), 14, n && fort ? NUIT : n ? TXT : GRIS, !!n && fort);
    return tableau('Ce qui existe près de chez vous', [T.interco ? 'Interco.' : 'Commune', T.epci ? 'Interco.' : ''], eq.map((x) => [OFFRE_NOMS[x.id] || x.libelle, [cell(c1, x.COM || 0, true)].concat(T.epci ? [cell(c2, x.EPCI || 0, false)] : [])]), 'Source : Insee, base permanente des équipements ' + (A.D.P.mil.bpe || '') + '.', largeur, [[c1, 'middle'], [c2, 'middle']]);
  }
  function sante(T, largeur = 370) {
    const z = T.f.zo || [], pc = T.f.ps; if (!z.length) return offre(T, 'sante', largeur);
    const cle = { zmed: 'mg', zide: 'inf', zmk: 'kine', zsf: 'sf', zdent: 'dent', zortho: 'ortho' }, court = { zmk: 'Kinésithérapeutes', zdent: 'Dentistes', zmed: 'Généralistes' };
    return tableau('Qui soigne sur place ?', ['Sur place', 'Classement de l’ARS'], z.map(([ch, prof, lib, pen]) => { const n = pc ? pc[cle[ch]] || 0 : null; return [court[ch] || prof, [(y) => t(172, y + 5, n === null ? 'n.d.' : F.nombre(n), 15, n ? NUIT : GRIS, !!n, 'middle'), (y) => t(212, y + 5, pen ? '▲ Manque le plus fort' : '● ' + lib.charAt(0).toUpperCase() + lib.slice(1), 13, pen ? '#7A1F5C' : GRIS, !!pen)]]; }),
      'ARS : Agence régionale de santé. Sources : Annuaire Santé (' + (A.D.P.mil.rpps || '') + '), zonages (' + (T.f.zd || '') + ').', largeur, [[172, 'middle'], [212, 'start']]);
  }
  function theme(T, code, largeur = 370, max = 9) {
    if (code === 'sante') return sante(T, largeur);
    if (code === 'services' || code === 'handicap') { const s = offre(T, code, largeur); if (s) return s; }
    const inds = T.f.th[code].g.map((k) => T.inds.find((i) => i.k === k)).filter(Boolean);
    return inds.length ? comparateur(T, inds.slice(0, max), largeur) : offre(T, code, largeur);
  }
  /** Calendrier : une route et ses bornes. */
  function frise(etapes, largeur = 860) {
    const pas = largeur / etapes.length, p = [`<rect x="0" y="62" width="${largeur}" height="30" fill="${NUIT}"/><path d="M8 77H${largeur}" stroke="#fff" stroke-width="3" stroke-dasharray="20 14"/>`]; let bas = 0;
    etapes.forEach(([rep, titre, det], k) => {
      const x = pas * k + 8, w = Math.min(46, pas * .3); let y = 122;
      p.push(`<path d="M${n1(x)} 74V${26}a${n1(w / 2)} 24 0 0 1 ${n1(w)} 0V74z" fill="#fff" stroke="${NUIT}" stroke-width="3"/><path d="M${n1(x + 1.5)} 34V26a${n1(w / 2 - 1.5)} 22 0 0 1 ${n1(w - 3)} 0v8z" fill="${JAUNE}"/>`, t(x + w / 2, 61, k + 1, 22, NUIT, true, 'middle'));
      couper(rep, 16, pas - 20, true, 2).forEach((l, i) => { if (i) y += 19; p.push(t(x, y, l, 16, GRIS, true)); });
      couper(titre, 19, pas - 20, true, 3).forEach((l) => { y += 24; p.push(t(x, y, l, 19, NUIT, true)); });
      if (det) couper(det, 15, pas - 24, false, 5).forEach((l) => { y += 20; p.push(t(x, y, l, 15, TXT)); });
      bas = Math.max(bas, y);
    });
    return svg(largeur, bas + 14, p.join(''), 'Étapes : ' + etapes.map((x) => x[1]).join(', '));
  }
  /** Chiffres de la commune : une petite série de barres par rubrique, avec la mention « donnée locale » (RG-03). */
  function local(rubs, largeur = 760) {
    const p = [], w = (largeur - 24) / 2; let x = 0, y = 0, hl = 0;
    rubs.forEach((r, k) => {
      const ans = Object.keys(r.valeurs).sort(), mx = Math.max(...ans.map((a) => r.valeurs[a]), 1); if (k % 2 === 0) { y += hl; hl = 0; x = 0; } else x = w + 24;
      let yy = y; for (const l of couper(r.libelle, 15, w - 4, true, 2)) { yy += 19; p.push(t(x, yy, l, 15, TXT, true)); } yy += 7;
      ans.forEach((a, i) => { const v = r.valeurs[a], pt = r.personnes && v > 0 && v < A.LOCAL.MIN, lb = pt ? 4 : Math.max(v ? 3 : 0, v / mx * (w - 150)), der = i === ans.length - 1;
        p.push(t(x, yy + 16, a, 14, der ? TXT : GRIS, der), `<rect x="${n1(x + 42)}" y="${yy + 2}" width="${n1(lb)}" height="18" rx="1.5" fill="${der ? ROUGE : '#E9AEB1'}"/>`, t(x + 50 + lb, yy + 16, A.LOCAL.montrer(r, v), 14, der ? ROUGE : GRIS, der)); yy += 23; });
      hl = Math.max(hl, yy - y + 12);
    });
    y += hl; p.push(t(0, y + 8, 'Donnée locale : totaux fournis par la commune ou ses partenaires.', 11.5, GRIS));
    return svg(largeur, y + 14, p.join(''), 'Chiffres locaux : ' + rubs.map((r) => r.libelle + ' ' + Object.keys(r.valeurs).sort().map((a) => a + ' : ' + A.LOCAL.montrer(r, r.valeurs[a])).join(', ')).join(' ; '));
  }
  /** Réponses à un questionnaire : une barre par réponse. */
  function questionnaire(groupes, largeur = 760) {
    const p = []; let y = 0;
    for (const [q, reps] of groupes) {
      const tot = reps.reduce((a, r) => a + r.nombre, 0) || 1; for (const l of couper(q, 15, largeur, true, 3)) { y += 19; p.push(t(0, y, l, 15, TXT, true)); } y += 6;
      for (const r of reps) { const pt = r.nombre > 0 && r.nombre < A.LOCAL.MIN, lb = pt ? 4 : r.nombre / tot * (largeur - 420); const [nm, tl] = [couper(r.reponse, 13.5, 236, false, 1)[0], 13.5];
        p.push(t(240, y + 16, nm, tl, TXT, false, 'end'), `<rect x="250" y="${y + 2}" width="${n1(Math.max(lb, 1))}" height="18" rx="1.5" fill="${NUIT}"/>`, t(258 + lb, y + 16, pt ? 'moins de 5 réponses' : F.nombre(r.nombre) + ' (' + (tot >= 20 ? F.nombre(r.nombre / tot * 100) + F.INS + '%' : 'sur ' + tot) + ')', 13.5, GRIS)); y += 24; }
      y += 12;
    }
    return svg(largeur, y, p.join(''), 'Réponses au questionnaire');
  }
  A.V = { e, lier, svg, t, couper, largeurTexte, icone, comparateur, centHabitants, theme, offre, frise, local, questionnaire, coul: { NUIT, ROUGE, JAUNE, AMBRE, PIN, TXT, GRIS, LIGNE } };
})(globalThis.ABS = globalThis.ABS || {});
