/* Classeurs Excel (écriture et lecture) et CSV, sans autre bibliothèque que JSZip. Aucune formule n'est lue ni écrite. */
(function (A) {
  'use strict';
  const x = (s) => String(s ?? '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const col = (n) => { let s = ''; for (n += 1; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + (n - 1) % 26) + s; return s; };
  const ENT = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n', NS = 'http://schemas.openxmlformats.org/', M = NS + 'spreadsheetml/2006/main';
  /* styles : 0 normal, 1 entête, 2 titre, 3 à remplir (fond jaune pâle), 4 exemple (italique gris), 5 gras, 6 nombre décimal, 7 texte replié */
  const STYLES = ENT + `<styleSheet xmlns="${M}"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.0###"/></numFmts><fonts count="5"><font><sz val="10"/><name val="Arial"/></font><font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Arial"/></font><font><b/><sz val="14"/><color rgb="FF283583"/><name val="Arial"/></font><font><i/><sz val="10"/><color rgb="FF5B6470"/><name val="Arial"/></font><font><b/><sz val="10"/><name val="Arial"/></font></fonts><fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF283583"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFFF8E1"/></patternFill></fill></fills><borders count="2"><border/><border><left style="thin"><color rgb="FFD5DAE3"/></left><right style="thin"><color rgb="FFD5DAE3"/></right><top style="thin"><color rgb="FFD5DAE3"/></top><bottom style="thin"><color rgb="FFD5DAE3"/></bottom></border></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="8"><xf applyAlignment="1"><alignment vertical="top"/></xf><xf fontId="1" fillId="2" borderId="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf><xf fontId="2" applyFont="1"/><xf fillId="3" borderId="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf><xf fontId="3" borderId="1" applyFont="1" applyBorder="1"/><xf fontId="4" applyFont="1"/><xf numFmtId="164" applyNumberFormat="1"/><xf applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf></cellXfs></styleSheet>`;
  /** feuilles : [{ nom, larg: [..], lignes: [[cellule|{v,s}]], figer: n, choix: [{ plage, liste }] }] */
  async function ecrire(feuilles) {
    const z = new window.BIB.JSZip();
    z.file('[Content_Types].xml', ENT + `<Types xmlns="${NS}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${feuilles.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')}</Types>`);
    z.file('_rels/.rels', ENT + `<Relationships xmlns="${NS}package/2006/relationships"><Relationship Id="rId1" Type="${NS}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>`);
    z.file('xl/workbook.xml', ENT + `<workbook xmlns="${M}" xmlns:r="${NS}officeDocument/2006/relationships"><sheets>${feuilles.map((f, i) => `<sheet name="${x(f.nom)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('')}</sheets></workbook>`);
    z.file('xl/_rels/workbook.xml.rels', ENT + `<Relationships xmlns="${NS}package/2006/relationships">${feuilles.map((_, i) => `<Relationship Id="rId${i + 1}" Type="${NS}officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('')}<Relationship Id="rId${feuilles.length + 1}" Type="${NS}officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`);
    z.file('xl/styles.xml', STYLES);
    feuilles.forEach((f, i) => {
      const rows = f.lignes.map((l, r) => `<row r="${r + 1}">` + l.map((c, k) => { const o = c !== null && typeof c === 'object' ? c : { v: c }, s = o.s ? ` s="${o.s}"` : '', ref = col(k) + (r + 1); if (o.v === null || o.v === undefined || o.v === '') return o.s ? `<c r="${ref}"${s}/>` : ''; if (typeof o.v === 'number') return `<c r="${ref}"${s || (Number.isInteger(o.v) ? '' : ' s="6"')}><v>${o.v}</v></c>`; return `<c r="${ref}"${s} t="inlineStr"><is><t xml:space="preserve">${x(o.v)}</t></is></c>`; }).join('') + '</row>').join('');
      const dv = (f.choix || []).map((c) => `<dataValidation type="list" allowBlank="1" showErrorMessage="0" sqref="${c.plage}"><formula1>"${x(c.liste.join(','))}"</formula1></dataValidation>`).join('');
      z.file(`xl/worksheets/sheet${i + 1}.xml`, ENT + `<worksheet xmlns="${M}"><sheetViews><sheetView workbookViewId="0"${i ? '' : ' tabSelected="1"'}>${f.figer ? `<pane ySplit="${f.figer}" topLeftCell="A${f.figer + 1}" activePane="bottomLeft" state="frozen"/>` : ''}</sheetView></sheetViews><cols>${(f.larg || []).map((w, k) => `<col min="${k + 1}" max="${k + 1}" width="${w}" customWidth="1"/>`).join('')}</cols><sheetData>${rows}</sheetData>${dv ? `<dataValidations count="${f.choix.length}">${dv}</dataValidations>` : ''}</worksheet>`);
    });
    return z.generateAsync({ type: 'blob', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', compression: 'DEFLATE' });
  }
  const MAXI = 15 * 1024 * 1024;
  const xml = (s) => { if (/<!DOCTYPE|<!ENTITY/i.test(s)) throw new Error('E-IMPORT-02'); const d = new DOMParser().parseFromString(s, 'application/xml'); if (d.getElementsByTagName('parsererror').length) throw new Error('E-IMPORT-02'); return d; };
  const tags = (n, t) => Array.from(n.getElementsByTagNameNS('*', t));
  async function lireXlsx(tampon) {
    let z; try { z = await window.BIB.JSZip.loadAsync(tampon); } catch (err) { throw Object.assign(new Error('E-IMPORT-02'), { cause: err }); }
    if (!z.file('xl/workbook.xml')) throw new Error('E-IMPORT-02');
    let total = 0; const lire = async (n) => { const f = z.file(n); if (!f) return null; const s = await f.async('string'); total += s.length; if (total > 60e6) throw new Error('E-IMPORT-03'); return s; };
    const rels = Object.fromEntries(tags(xml(await lire('xl/_rels/workbook.xml.rels')), 'Relationship').map((r) => [r.getAttribute('Id'), r.getAttribute('Target').replace(/^\/?(xl\/)?/, '')]));
    const ss = await lire('xl/sharedStrings.xml'), part = ss ? tags(xml(ss), 'si').map((s) => tags(s, 't').filter((t) => t.parentNode.localName !== 'rPh').map((t) => t.textContent).join('')) : [], out = {};
    for (const s of tags(xml(await lire('xl/workbook.xml')), 'sheet').slice(0, 30)) {
      const id = s.getAttributeNS(NS + 'officeDocument/2006/relationships', 'id') || s.getAttribute('r:id'), src = await lire('xl/' + rels[id]); if (!src) continue;
      const l = []; for (const c of tags(xml(src), 'c')) {
        const m = (c.getAttribute('r') || '').match(/^([A-Z]+)(\d+)$/); if (!m) continue; const r = +m[2] - 1, k = [...m[1]].reduce((a, h) => a * 26 + h.charCodeAt(0) - 64, 0) - 1; if (r > 20000 || k > 60) continue;
        const ty = c.getAttribute('t'), v = tags(c, 'v')[0]; let val = ty === 'inlineStr' ? tags(c, 't').map((t) => t.textContent).join('') : v ? v.textContent : ''; if (ty === 's') val = part[+val] ?? ''; else if (!ty || ty === 'n') val = val === '' ? '' : Number(val);
        (l[r] = l[r] || [])[k] = val;
      }
      out[s.getAttribute('name')] = Array.from(l, (r) => Array.from(r || [], (c) => c ?? ''));
    }
    return out;
  }
  function lireCsv(texte) {
    const s = texte.replace(/^\ufeff/, ''), t = s.split('\n', 5).join('\n'), sep = [';', '\t', ','].map((c) => [t.split(c).length, c]).sort((a, b) => b[0] - a[0])[0][1], l = [[]]; let c = '', q = false;
    for (let i = 0; i < s.length; i++) { const h = s[i]; if (q) { if (h === '"') { if (s[i + 1] === '"') { c += '"'; i++; } else q = false; } else c += h; } else if (h === '"' && c === '') q = true; else if (h === sep) { l[l.length - 1].push(c); c = ''; } else if (h === '\n') { l[l.length - 1].push(c.replace(/\r$/, '')); c = ''; l.push([]); } else c += h; }
    l[l.length - 1].push(c); return l.filter((r) => r.some((x) => x.trim() !== ''));
  }
  /** Fichier choisi par l'utilisateur → { nom de feuille : lignes }. */
  async function lire(fichier) {
    if (fichier.size > MAXI) throw new Error('E-IMPORT-03');
    const b = await fichier.arrayBuffer(), u = new Uint8Array(b);
    if (u[0] === 0x50 && u[1] === 0x4b) return lireXlsx(b);
    if (u[0] === 0xd0 && u[1] === 0xcf) throw new Error('E-IMPORT-04');
    if (u.slice(0, 2000).some((o) => o === 0)) throw new Error('E-IMPORT-02');
    let s = new TextDecoder('utf-8').decode(b); if (s.includes('\ufffd')) s = new TextDecoder('windows-1252').decode(b);
    return { [fichier.name]: lireCsv(s) };
  }
  const sur = (s) => (typeof s === 'string' && /^[=+\-@\t]/.test(s) && !/^[+-]?[\d\s,.]+/.test(s) ? "'" + s : s);
  const csv = (l) => '\ufeff' + l.map((r) => r.map((c) => { const s = String(sur(c) ?? '').replace('.', typeof c === 'number' ? ',' : '.'); return /[";\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }).join(';')).join('\r\n');

  /** Tableur à remplir par la commune : toutes les cases jaunes, un exemple par feuille. */
  function modele(T, p) {
    const a = new Date().getFullYear(), ans = [a - 2, a - 1, a], noms = T.themes.map((t) => t.nom), E = (l) => l.map((v) => ({ v, s: 1 })), J = (n) => Array.from({ length: n }, () => ({ v: '', s: 3 })), ex = (l) => l.map((v) => ({ v, s: 4 })), par = Object.fromEntries((p ? p.rubriques : []).map((r) => [r.id, r]));
    const nomTh = (c) => (T.themes.find((t) => t.code === c) || {}).nom;
    return ecrire([
      { nom: 'Lisez-moi', larg: [110], lignes: [[{ v: 'Vos chiffres pour compléter l’analyse des besoins sociaux ' + A.F.lieu.de(T.nom), s: 2 }], [''], [{ v: 'Remplissez les cases jaunes des feuilles suivantes. Tout est facultatif : une seule ligne suffit.', s: 7 }], [{ v: 'N’écrivez que des totaux : « 42 aides en ' + a + ' ». Jamais de nom, d’adresse, de date de naissance ni de numéro de dossier : l’outil refuse ces fichiers.', s: 7 }], [{ v: 'Laissez vide ce que vous ne connaissez pas. Écrivez 0 seulement si le total est vraiment zéro.', s: 7 }], [{ v: 'Les lignes « Exemple » ne sont jamais lues.', s: 7 }], [{ v: 'Ensuite, dans l’outil : étape 3, bouton « Importer un tableur ».', s: 7 }], [''], [{ v: 'Activité', s: 5 }], [{ v: 'Les chiffres d’activité du CCAS et de ses partenaires, par année. Vous pouvez ajouter vos propres lignes en bas, avec leur thème.', s: 7 }], [{ v: 'Questionnaire', s: 5 }], [{ v: 'Le nombre de réponses à chaque question posée aux habitants.', s: 7 }], [{ v: 'Quartiers', s: 5 }], [{ v: 'Des totaux par quartier, si vous les connaissez.', s: 7 }], [{ v: 'Acteurs', s: 5 }], [{ v: 'Les associations, services et équipements qui manquent dans les données publiques (noms de structures, pas de personnes).', s: 7 }], [{ v: 'Observations', s: 5 }], [{ v: 'Ce que disent les partenaires et les habitants, sans désigner personne.', s: 7 }]] },
      { nom: 'Activité', larg: [62, 14, 24, 11, 11, 11], figer: 1, choix: [{ plage: 'C3:C80', liste: noms }], lignes: [E(['Rubrique', 'Unité', 'Thème', ...ans]), ex(['Exemple : Aides financières accordées', 'aides', 'Revenus', 118, 131, 142])].concat(A.RUBRIQUES.map((r) => [r.libelle, r.unite, nomTh(r.theme)].concat(ans.map((y) => ({ v: par[r.id] ? par[r.id].valeurs[y] : '', s: 3 })))), (p ? p.rubriques.filter((r) => r.libre) : []).map((r) => [{ v: r.libelle, s: 3 }, { v: r.unite, s: 3 }, { v: nomTh(r.theme), s: 3 }].concat(ans.map((y) => ({ v: r.valeurs[y], s: 3 })))), Array.from({ length: 15 }, () => J(6))) },
      { nom: 'Questionnaire', larg: [70, 40, 20], figer: 1, lignes: [E(['Question', 'Réponse', 'Nombre de réponses']), ex(['Exemple : En cas de difficulté, savez-vous à qui vous adresser ?', 'oui', 57])].concat((p ? p.questionnaire : []).map((q) => [q.question, q.reponse, q.nombre]), Array.from({ length: 40 }, () => J(3))) },
      { nom: 'Quartiers', larg: [34, 50, 14, 18], figer: 1, lignes: [E(['Quartier', 'Indicateur', 'Valeur', 'Unité']), ex(['Exemple : Centre-bourg', 'Foyers aidés en ' + a, 23, 'foyers'])].concat((p ? p.quartiers : []).map((q) => [q.quartier, q.indicateur, q.valeur, q.unite]), Array.from({ length: 40 }, () => J(4))) },
      { nom: 'Acteurs', larg: [46, 44, 24, 28], figer: 1, choix: [{ plage: 'C3:C60', liste: noms }], lignes: [E(['Structure', 'Ce qu’elle fait', 'Thème', 'Commune']), ex(['Exemple : Épicerie solidaire', 'aide alimentaire', 'Revenus', T.nom])].concat((p ? p.acteurs : []).map((q) => [q.nom, q.type, nomTh(q.theme), q.commune]), Array.from({ length: 40 }, () => J(4))) },
      { nom: 'Observations', larg: [24, 110], figer: 1, choix: [{ plage: 'A3:A60', liste: noms }], lignes: [E(['Thème', 'Observation']), ex(['Exemple', 'Les demandes d’aide pour l’énergie arrivent désormais dès octobre.'])].concat(p ? Object.entries(p.observations).flatMap(([c, l]) => l.map((o) => [nomTh(c), o])) : [], Array.from({ length: 40 }, () => J(2))) },
    ]);
  }
  /** Range un classeur importé dans le dossier. Renvoie { ajouts, alertes } ou lève E-IMPORT-01 (donnée de personne), E-IMPORT-05 (rien de reconnu). */
  function importer(feuilles, p) {
    for (const [nom, l] of Object.entries(feuilles)) { const f = A.CONF.tableau(l); if (f) throw Object.assign(new Error('E-IMPORT-01'), { detail: 'Feuille « ' + nom + ' », ' + f.ou + ' : ' + f.quoi + '.' }); }
    const n = { rubriques: 0, questionnaire: 0, quartiers: 0, acteurs: 0, observations: 0 }, alertes = [], L = A.LOCAL, th = Object.fromEntries(A.D.P.themes.flatMap(([c, x, y]) => [[A.D.cle(x), c], [A.D.cle(y), c]]));
    for (const l of Object.values(feuilles)) {
      const q = L.lireListe(l, [['question', /^question/i, 1], ['reponse', /^r[ée]ponse/i, 1], ['nombre', /^(nombre|effectif|total)/i, 1]]);
      const z = !q && L.lireListe(l, [['quartier', /^(quartier|secteur|hameau)/i, 1], ['indicateur', /^(indicateur|chiffre|rubrique)/i, 1], ['valeur', /^(valeur|nombre|total)/i, 1], ['unite', /^unit/i, 0]]);
      const a = !q && !z && L.lireListe(l, [['nom', /^(structure|organisme|association|acteur)/i, 1], ['type', /(fait|type|activit|mission)/i, 1], ['theme', /^th[èe]me/i, 0], ['commune', /^commune/i, 0]]);
      const o = !q && !z && !a && L.lireListe(l, [['theme', /^th[èe]me/i, 1], ['observation', /^(observation|constat|remarque)/i, 1]]);
      if (q) for (const r of q) { const v = L.lire(r.nombre); if (!r.question && !r.reponse) continue; if (v === null) { if (r.nombre !== '') alertes.push('Questionnaire : « ' + String(r.nombre).slice(0, 20) + ' » n’est pas un nombre.'); continue; } const d = p.questionnaire.find((y) => y.question === r.question && y.reponse === r.reponse); if (d) d.nombre = v; else p.questionnaire.push({ question: String(r.question).slice(0, 200), reponse: String(r.reponse).slice(0, 120), nombre: v }); n.questionnaire++; }
      else if (z) for (const r of z) { const v = L.lire(r.valeur); if (v === null || !r.quartier) continue; const d = p.quartiers.find((y) => y.quartier === r.quartier && y.indicateur === r.indicateur); if (d) d.valeur = v; else p.quartiers.push({ quartier: String(r.quartier).slice(0, 80), indicateur: String(r.indicateur).slice(0, 120), valeur: v, unite: String(r.unite || '').slice(0, 30) }); n.quartiers++; }
      else if (a) for (const r of a) { if (!r.nom) continue; const c = th[A.D.cle(r.theme)] || 'services'; if (!p.acteurs.some((y) => A.D.cle(y.nom) === A.D.cle(r.nom) && y.theme === c)) { p.acteurs.push({ nom: String(r.nom).slice(0, 120), type: String(r.type).slice(0, 80), theme: c, commune: String(r.commune || '').slice(0, 80) }); n.acteurs++; } }
      else if (o) for (const r of o) { if (!r.observation) continue; const c = th[A.D.cle(r.theme)] || 'services', ob = (p.observations[c] = p.observations[c] || []); if (!ob.includes(r.observation)) { ob.push(String(r.observation).slice(0, 600)); n.observations++; } }
      else if (l.some((r) => r.some((c) => /^20\d{2}$/.test(String(c ?? '').trim())))) { const r = L.lireActivite(l); alertes.push(...r.alertes); for (const y of r.rubriques) { const d = p.rubriques.find((w) => w.id === y.id); if (d) Object.assign(d.valeurs, y.valeurs); else p.rubriques.push(y); n.rubriques++; } }
    }
    if (!Object.values(n).some(Boolean)) throw Object.assign(new Error('E-IMPORT-05'), { alertes });
    return { ajouts: n, alertes };
  }
  /** Toutes les données, pour les réutiliser ailleurs. */
  function donnees(C) {
    const T = C.T, E = (l) => l.map((v) => ({ v, s: 1 })), P = A.D.P, ep = !!T.epci;
    return ecrire([
      { nom: 'Indicateurs', larg: [26, 60, 26, 14, 14, 14, 14, 26, 14, 14, 50, 14, 60, 70], figer: 1, lignes: [E(['Thème', 'Indicateur', 'Unité', T.nom, ep ? T.epci.nom : 'Interco.', T.dep.nom, 'France', 'Lecture', 'Effectif', 'Base', 'Source', 'Millésime', 'Définition', 'Pourquoi n.d.'])].concat(T.inds.map((i) => [(T.themes.find((t) => t.code === i.theme) || {}).nom, i.libelle, i.unite, i.valeurs.COM ?? 'n.d.', ep ? i.valeurs.EPCI ?? 'n.d.' : '', i.valeurs.DEP ?? 'n.d.', i.valeurs.FR ?? 'n.d.', i.sens ? (i.faible ? 'Effectif faible' : A.CLASSES[i.classe] || '') : 'Contexte', i.num.COM ?? '', i.den.COM ?? '', (P.sources[i.source] || [''])[0], String(i.millesime ?? ''), i.definition, i.raison])) },
      { nom: 'Vos chiffres', larg: [26, 64, 16, 10, 14, 30], figer: 1, lignes: [E(['Thème', 'Rubrique', 'Unité', 'Année', 'Valeur', 'Origine'])].concat(C.p.rubriques.flatMap((r) => Object.keys(r.valeurs).sort().map((a) => [(T.themes.find((t) => t.code === r.theme) || {}).nom, r.libelle, r.unite, a, r.personnes && r.valeurs[a] > 0 && r.valeurs[a] < A.LOCAL.MIN ? 'moins de 5' : r.valeurs[a], 'donnée locale']))) },
      { nom: 'Équipements', larg: [60, 14, 14, 14], figer: 1, lignes: [E(['Équipement', T.nom, 'Interco.', T.sansDep ? 'Ensemble' : T.dep.nom])].concat(T.equipements.map((q) => [q.libelle, q.COM, q.EPCI ?? '', q.DEP])) },
      { nom: 'Sources', larg: [90, 90], lignes: [E(['Source', 'Adresse'])].concat(Object.values(P.sources), [['', ''], ['Données publiques préparées le ' + P.date + '. Licence ouverte Etalab 2.0.', '']]) },
    ]);
  }
  A.TAB = { ecrire, lire, lireCsv, csv, modele, importer, donnees };
})(globalThis.ABS = globalThis.ABS || {});
