/* Le dossier de travail d'une commune : ce qu'elle a retenu, corrigé, ajouté. Enregistré dans un fichier, jamais ailleurs (RG-01). */
(function (A) {
  'use strict';
  const FORMAT = 1;
  const copie = (o) => JSON.parse(JSON.stringify(o));
  function enjeu(T, code, x) {
    const P = A.D.P, qs = P.questions[code] || [];
    return { theme: code, titre: x ? x.ti : T.f.th[code].t, constats: x ? x.co.slice() : T.f.th[code].p.slice(0, 2), questions: qs.slice(0, 2), piste: P.pistes[code] || '', garde: true };
  }
  /** Premier jet : les sujets repérés dans les données publiques, à relire. */
  function nouveau(T) {
    return { format: FORMAT, outil: 'abs-autonome', dep: T.dep.code, code: T.code, nom: T.nom, relu: false /* RG-09 */, auteur: T.f.au, logo: null, resume: T.f.re.slice(), enjeux: T.f.en.map((x) => enjeu(T, x.th, x)),
      messages: {}, commentaires: {}, observations: {}, rubriques: [], acteurs: [], questionnaire: [], quartiers: [], partenaires: A.D.P.partenaires.slice() };
  }
  const texte = (x, n = 600) => String(x ?? '').slice(0, n), liste = (x, n = 200) => (Array.isArray(x) ? x.slice(0, n) : []);
  /** Relit un fichier enregistré : chaque champ est contrôlé, rien d'inconnu n'est gardé. */
  function relire(o) {
    if (!o || o.outil !== 'abs-autonome') throw new Error('E-REPRISE-01');
    if (o.format > FORMAT) throw new Error('E-REPRISE-02');
    if (o.dep !== A.D.P.dep.code) throw Object.assign(new Error('E-REPRISE-03'), { dep: texte(o.dep, 5) });
    const T = A.D.territoire(texte(o.code, 9)); if (!T) throw new Error('E-REPRISE-04');
    const p = nouveau(T), codes = new Set(T.themes.map((t) => t.code)), th = (c) => (codes.has(c) ? c : 'services'), num = (v) => (typeof v === 'number' && Number.isFinite(v) && v >= 0 ? v : null);
    p.relu = !!o.relu; p.auteur = texte(o.auteur, 120) || p.auteur; p.resume = liste(o.resume, 12).map((x) => texte(x));
    if (o.logo && /^data:image\/(png|jpeg);base64,[A-Za-z0-9+/=]+$/.test(o.logo.url || '') && o.logo.l > 0 && o.logo.h > 0) p.logo = { url: o.logo.url, l: +o.logo.l, h: +o.logo.h };
    p.enjeux = liste(o.enjeux, 12).map((x) => ({ theme: th(x.theme), titre: texte(x.titre, 200), constats: liste(x.constats, 8).map((c) => texte(c)), questions: liste(x.questions, 5).map((c) => texte(c)), piste: texte(x.piste), garde: x.garde !== false }));
    for (const c of codes) {
      if (o.messages && o.messages[c]) p.messages[c] = texte(o.messages[c], 200);
      if (o.commentaires && Array.isArray(o.commentaires[c])) p.commentaires[c] = liste(o.commentaires[c], 8).map((x) => texte(x));
      if (o.observations && Array.isArray(o.observations[c])) p.observations[c] = liste(o.observations[c], 30).map((x) => texte(x));
    }
    const ref = Object.fromEntries(A.RUBRIQUES.map((r) => [r.id, r]));
    p.rubriques = liste(o.rubriques, 120).map((r) => { const v = {}; for (const [a, x] of Object.entries(r.valeurs || {})) if (/^20\d{2}$/.test(a) && num(x) !== null) v[a] = x; return ref[r.id] ? { ...ref[r.id], valeurs: v } : { id: 'libre_' + A.D.cle(texte(r.libelle, 120)).replace(/ /g, '_').slice(0, 40), libre: true, theme: th(r.theme), libelle: texte(r.libelle, 120), unite: texte(r.unite, 30), personnes: r.personnes !== false, lien: [], valeurs: v }; }).filter((r) => Object.keys(r.valeurs).length);
    p.acteurs = liste(o.acteurs, 300).map((x) => ({ nom: texte(x.nom, 120), type: texte(x.type, 80), theme: th(x.theme), commune: texte(x.commune, 80) })).filter((x) => x.nom);
    p.questionnaire = liste(o.questionnaire, 200).map((x) => ({ question: texte(x.question, 200), reponse: texte(x.reponse, 120), nombre: num(x.nombre) })).filter((x) => x.question && x.nombre !== null);
    p.quartiers = liste(o.quartiers, 300).map((x) => ({ quartier: texte(x.quartier, 80), indicateur: texte(x.indicateur, 120), valeur: num(x.valeur), unite: texte(x.unite, 30) })).filter((x) => x.quartier && x.valeur !== null);
    if (Array.isArray(o.partenaires)) p.partenaires = liste(o.partenaires, 60).map((x) => texte(x, 200));
    return p;
  }
  const vue = (T, p) => {
    const parTheme = (c) => p.rubriques.filter((r) => r.theme === c);
    return { message: (c) => p.messages[c] || T.f.th[c].t, commentaires: (c) => p.commentaires[c] || T.f.th[c].p, rubriques: parTheme, observations: (c) => p.observations[c] || [], acteurs: (c) => p.acteurs.filter((x) => x.theme === c),
      phrasesLocales: (c) => { const l = parTheme(c).flatMap((r) => A.LOCAL.phrases(T, r)); const t = c === 'revenus' && A.LOCAL.tauxAccord(p.rubriques); return t ? l.concat([t]) : l; }, enjeux: p.enjeux.filter((e) => e.garde),
      questions: (c) => A.D.P.questions[c] || [], questionnaire: Object.entries(p.questionnaire.reduce((o, x) => { (o[x.question] = o[x.question] || []).push(x); return o; }, {})) };
  };
  /** RG-10 : âge des données en mois. */
  const ageMois = (date, ref = new Date()) => { const d = new Date(date + 'T12:00:00'); return (ref.getFullYear() - d.getFullYear()) * 12 + ref.getMonth() - d.getMonth() - (ref.getDate() < d.getDate() ? 1 : 0); };
  A.PROJET = { nouveau, relire, vue, enjeu, copie, ageMois, FORMAT };
})(globalThis.ABS = globalThis.ABS || {});
