/* Un test au moins par règle de gestion de la SPEC. Chiffres locaux et noms : inventés. */
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const R = path.join(__dirname, '..'), lire = (f) => fs.readFileSync(path.join(R, f), 'utf8');
function charger() {
  const ctx = vm.createContext({ console, Date, URL });
  for (const f of ['nombres', 'rubriques', 'confidentialite', 'donnees', 'local', 'projet']) vm.runInContext(lire('src/coeur/' + f + '.js'), ctx, { filename: f });
  ctx.__p = lire('tests/donnees/paquet-essai.json');
  vm.runInContext('ABS.D.charger(JSON.parse(__p))', ctx);
  return ctx.ABS;
}
const A = charger(), T = A.D.territoire('45155'), rub = (id, valeurs) => ({ ...A.RUBRIQUES.find((r) => r.id === id), valeurs });
const eg = (a, b, m) => assert.equal(JSON.stringify(a), JSON.stringify(b), m);

test('RG-01 aucun envoi : la page interdit toute connexion et le code n’en contient pas', () => {
  const page = lire('src/page.html');
  assert.match(page, /connect-src 'none'/); assert.match(page, /default-src 'none'/);
  for (const d of ['coeur', 'ui', 'documents']) for (const f of fs.readdirSync(path.join(R, 'src', d))) if (f.endsWith('.js')) assert.doesNotMatch(lire('src/' + d + '/' + f), /\bfetch\(|XMLHttpRequest|WebSocket|sendBeacon|EventSource/, f);
});
test('RG-02 aucune IA : mêmes données, mêmes phrases', () => {
  const B = charger(), r = rub('aides_demandees', { 2024: 120, 2026: 180 });
  eg(A.LOCAL.phrases(T, r), B.LOCAL.phrases(B.D.territoire('45155'), r));
  eg(A.PROJET.nouveau(T), B.PROJET.nouveau(B.D.territoire('45155')));
});
test('RG-03 chaque chiffre public porte une source et une année', () => {
  assert.ok(T.inds.length > 60);
  for (const i of T.inds) { assert.ok(A.D.P.sources[i.source], i.id + ' sans source'); assert.ok(String(i.millesime || '').match(/\d{4}/), i.id + ' sans année'); }
});
test('RG-04 chaque n.d. a une raison, dans toutes les communes de l’essai', () => {
  for (const c of Object.keys(A.D.P.com).concat(Object.keys(A.D.P.int))) for (const i of A.D.territoire(c).inds) if (i.valeurs.COM === null) assert.ok(i.raison.length > 10, c + ' ' + i.id);
});
test('RG-05 un écart est un sujet à examiner, jamais une conclusion', () => {
  assert.equal(A.STATUTS.fort[0], 'Écart à examiner');
  const s = A.LOCAL.signaux([rub('aides_demandees', { 2024: 100, 2026: 130 }), rub('aide_energie', { 2024: 100, 2026: 110 }), rub('violences', { 2024: 2, 2026: 9 })]);
  eg(s.map((x) => x.r.id), ['aides_demandees']);
});
test('RG-06 un tableau nominatif est refusé', () => {
  for (const t of [[['Nom', 'Prénom', 'Montant'], ['Exemple', 'Alix', 50]], [['Date de naissance', 'Aide'], ['1950', 'oui']], [['Adresse', 'Total'], ['1 rue Fictive', 3]], [['Contact'], ['alix@exemple.fr']], [['Suivi'], ['06 00 00 00 00']], [['Suivi'], ['Mme Fictive a reçu une aide']], [['N° allocataire'], ['0000000']]]) assert.ok(A.CONF.tableau(t), JSON.stringify(t));
  assert.ok(A.CONF.tableau([['Passage']].concat(['01/02/2026', '02/02/2026', '03/02/2026', '04/02/2026', '05/02/2026'].map((d) => [d]))));
});
test('RG-06 un tableau de totaux est accepté', () => {
  assert.equal(A.CONF.tableau([['Rubrique', '2024', '2025'], ['Aides financières accordées', 118, 131], ['Montant', '12 540,50', 13000]]), null);
  assert.equal(A.CONF.texte('Les demandes pour l’énergie arrivent dès octobre, surtout chez les retraités.'), null);
});
test('RG-07 un total de 1 à 4 personnes est écrit « moins de 5 »', () => {
  const r = rub('violences', {});
  eg([0, 1, 4, 5, null].map((v) => A.LOCAL.montrer(r, v)), ['0', 'moins de 5', 'moins de 5', '5', '—']);
  assert.equal(A.LOCAL.montrer(rub('aides_montant', {}), 3), '3\u00a0€');
  assert.match(A.LOCAL.phrases(T, rub('violences', { 2025: 3, 2026: 9 }))[0], /moins de 5 en 2025/);
});
test('RG-07 pas de pourcentage d’évolution sur moins de 20 personnes', () => {
  assert.equal(A.LOCAL.variation(rub('violences', { 2024: 10, 2026: 19 })), null);
  assert.equal(Math.round(A.LOCAL.variation(rub('aides_demandees', { 2024: 120, 2026: 180 }))), 50);
});
test('RG-08 la donnée locale ne remplace jamais la donnée publique', () => {
  const avant = JSON.stringify(A.D.territoire('45155').inds), p = A.PROJET.nouveau(T); p.rubriques.push(rub('rsa_suivis', { 2026: 400 }));
  const v = A.PROJET.vue(T, p);
  assert.equal(JSON.stringify(A.D.territoire('45155').inds), avant);
  assert.match(v.phrasesLocales('insertion').join(' '), /Repère public/);
});
test('RG-09 « Version de travail » tant que rien n’est relu', () => {
  assert.equal(A.PROJET.nouveau(T).relu, false);
  assert.match(lire('src/documents/word.js'), /C\.p\.relu \? '' : ' · version de travail'/);
});
test('RG-10 alerte au-delà de quinze mois, y compris aux bornes de mois et d’année', () => {
  const m = (a, b) => A.PROJET.ageMois(a, new Date(b + 'T12:00:00'));
  eg([m('2026-12-22', '2026-12-31'), m('2026-12-22', '2027-01-21'), m('2026-12-22', '2027-01-22'), m('2026-12-31', '2027-01-01'), m('2028-02-29', '2029-02-28'), m('2026-12-22', '2028-03-21'), m('2026-12-22', '2028-03-22')], [0, 0, 1, 0, 11, 14, 15]);
  // changement d’heure : fin mars et fin octobre ne décalent pas le calcul
  eg([m('2027-03-27', '2027-04-27'), m('2027-03-28', '2027-10-31'), m('2027-10-31', '2027-11-30')], [1, 7, 0]);
});
test('Lecture du tableau d’activité : totaux, cases vides, erreurs, lignes ajoutées', () => {
  const r = A.LOCAL.lireActivite([['Rubrique', 'Unité', 'Thème', 2024, 2025], ['Exemple : à ignorer', '', '', 1, 1], ['Aides financières accordées', '', '', '1 250', ''], ['Paniers solidaires', 'paniers', 'Revenus', 40, 'beaucoup']]);
  eg(r.rubriques.map((x) => [x.id, x.theme, x.valeurs]), [['aides_accordees', 'revenus', { 2024: 1250 }], ['libre_paniers_solidaires', 'revenus', { 2024: 40 }]]);
  assert.equal(r.alertes.length, 1); assert.match(r.alertes[0], /n’est pas un nombre/);
});
test('Reprise : aller-retour fidèle, fichier étranger ou d’un autre département refusé', () => {
  const p = A.PROJET.nouveau(T); p.rubriques.push(rub('aides_demandees', { 2026: 180 })); p.observations.logement = ['Constat fictif.']; p.relu = true;
  eg(A.PROJET.relire(JSON.parse(JSON.stringify(p))), p);
  assert.throws(() => A.PROJET.relire({ outil: 'autre' }), /E-REPRISE-01/); assert.throws(() => A.PROJET.relire({ ...p, format: 99 }), /E-REPRISE-02/);
  assert.throws(() => A.PROJET.relire({ ...p, dep: '86' }), /E-REPRISE-03/); assert.throws(() => A.PROJET.relire({ ...p, code: '45999' }), /E-REPRISE-04/);
  assert.equal(A.PROJET.relire({ ...p, logo: { url: 'https://exemple.test/logo.png', l: 1, h: 1 } }).logo, null);
});
test('Grammaire des noms de lieux', () => {
  const l = A.F.lieu; eg([l.de('Amilly'), l.de('Le Malesherbois'), l.a('Le Malesherbois'), l.de('Les Choux'), l.a('Gien')], ['d’Amilly', 'du Malesherbois', 'au Malesherbois', 'des Choux', 'à Gien']);
});
test('RG-11 recherche par nom, code postal ou code Insee', () => {
  const l = A.D.liste(), noms = (q) => A.D.trouver(l, q).map((x) => x.nom), g = A.D.P.com['45155'];
  eg(noms('45155').filter((x) => x === 'Gien'), ['Gien']); assert.equal(A.D.trouver(l, '45155').find((x) => x.nom === 'Gien').par, 'insee');
  assert.ok(noms(g.po[0]).includes('Gien')); assert.ok(noms(g.po[0]).length > 1, 'un code postal est partagé'); assert.ok(noms(g.po[0].slice(0, 3)).includes('Gien'));
  assert.ok(noms('gien').includes('Gien')); eg(noms('99999'), []); eg(A.D.postaux(['1', '2', '3']), '1 et 2 autres');
});
test('Paris : le repère est la France, pas Paris', () => {
  const B = charger(), P = JSON.parse(lire('tests/donnees/paquet-essai.json')); P.dep.ref = 'France'; B.D.charger(P);
  const t = B.D.territoire('45155'); assert.equal(t.dep.nom, 'France'); assert.equal(t.sansDep, true); assert.equal(B.CLASSES.proche, 'Proche de la moyenne nationale');
});
test('Jeu de référence : le travail d’exemple donne toujours les mêmes phrases', () => {
  const p = A.PROJET.relire(JSON.parse(lire('tests/donnees/travail-exemple.json'))), v = A.PROJET.vue(T, p);
  const s = Object.fromEntries(['revenus', 'menages', 'logement'].map((c) => [c, { message: v.message(c), locales: v.phrasesLocales(c), observations: v.observations(c) }]));
  const f = path.join(__dirname, 'reference', 'travail-exemple-attendu.json');
  if (process.env.ECRIRE_REFERENCE) fs.writeFileSync(f, JSON.stringify(s, null, 1) + '\n');
  assert.deepEqual(JSON.parse(JSON.stringify(s)), JSON.parse(fs.readFileSync(f, 'utf8')));
});
