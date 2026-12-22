/* Interface : cinq étapes, une fiche de travail en mémoire, aucun envoi (RG-01). */
(function (A) {
  'use strict';
  const APP_VERSION = '1.3.0', V = A.V, F = A.F, e = V.e, $ = (id) => document.getElementById(id);
  const E = { etape: 1, T: null, p: null, vue: 'essentiel', onglet: 'activite', modifie: false, msg: null, liste: [] };
  const ETAPES = [[1, 'Ma commune'], [2, 'Comprendre'], [3, 'Compléter'], [4, 'Relire et choisir'], [5, 'Télécharger']];
  const ERREURS = {
    'E-IMPORT-01': ['Ce fichier contient des informations sur des personnes', 'Il n’a pas été lu et rien n’en est gardé. L’outil n’accepte que des totaux, par exemple « 42 aides en 2026 ».'],
    'E-IMPORT-02': ['Ce fichier n’est pas un tableur lisible', 'Enregistrez-le au format .xlsx ou .csv, puis recommencez.'],
    'E-IMPORT-03': ['Ce fichier est trop volumineux', 'La limite est de 15 Mo. Un tableau de totaux pèse beaucoup moins : vérifiez qu’il ne s’agit pas d’une liste de dossiers.'],
    'E-IMPORT-04': ['Ce fichier est protégé ou dans un ancien format', 'Ouvrez-le dans Excel, retirez le mot de passe, puis enregistrez-le au format .xlsx.'],
    'E-IMPORT-05': ['Aucun tableau reconnu dans ce fichier', 'Utilisez le tableur modèle, ou une première ligne avec « Rubrique » et des années (2024, 2025, 2026).'],
    'E-REPRISE-01': ['Ce fichier ne vient pas d’ABS autonome', 'Choisissez un fichier dont le nom commence par « Mon ABS ».'],
    'E-REPRISE-02': ['Ce travail a été fait avec une version plus récente', 'Téléchargez la dernière version de l’outil, puis recommencez.'],
    'E-REPRISE-03': ['Ce travail concerne un autre département', 'Ouvrez l’outil de ce département pour le reprendre.'],
    'E-REPRISE-04': ['La commune de ce travail n’existe plus dans les données', 'Elle a peut-être fusionné : choisissez la nouvelle commune et importez à nouveau vos chiffres.'],
    'E-IMAGE-01': ['Le navigateur n’a pas pu créer une image', 'Fermez les autres onglets, puis recommencez.'],
    'E-LOGO-01': ['Ce logo ne peut pas être utilisé', 'Choisissez une image PNG ou JPG de moins de 2 Mo.'],
    'E-TEXTE-01': ['Ce texte semble désigner une personne', 'Décrivez la situation sans nom, ni numéro, ni date de naissance.'],
  };
  const toast = (s) => { $('toast').textContent = s; clearTimeout(toast.t); toast.t = setTimeout(() => { $('toast').textContent = ''; }, 6000); };
  const change = () => { E.modifie = true; };
  function erreur(err) {
    const [t, r] = ERREURS[err.message] || ['Une erreur inattendue s’est produite', 'Rechargez la page, reprenez votre fichier de travail, puis recommencez.'];
    if (!ERREURS[err.message]) console.error(err);
    E.msg = { type: 'ko', titre: t, texte: [err.detail, r].filter(Boolean).join(' '), code: ERREURS[err.message] ? err.message : 'E-INCONNUE', liste: err.alertes || [] };
    dessiner(); const m = document.querySelector('.msg.ko'); if (m) m.scrollIntoView({ block: 'center' });
  }
  const message = () => { const m = E.msg; return m ? `<div class="msg ${m.type}" role="${m.type === 'ko' ? 'alert' : 'status'}"><b>${e(m.titre)}</b><br>${e(m.texte || '')}${m.liste && m.liste.length ? `<ul>${m.liste.slice(0, 8).map((x) => `<li>${e(x)}</li>`).join('')}</ul>` : ''}${m.code ? `<br><small>${e(m.code)}</small>` : ''}</div>` : ''; };
  const nomFichier = (n) => ('ABS ' + E.T.nom + ' - ' + n).replace(/[’']/g, ' ').replace(/[^\p{L}\p{N} ._-]/gu, '').replace(/ +/g, ' ');
  function telecharger(blob, nom) { const u = URL.createObjectURL(blob), a = document.createElement('a'); a.href = u; a.download = nom; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); toast('« ' + nom + ' » est dans vos téléchargements.'); }
  const st = (s) => { const x = A.STATUTS[s]; return `<span class="statut" style="color:${x[1]}">${x[2]} ${e(x[0])}</span>`; };
  const tuiles = (l) => `<div class="tuiles">${l.map((x) => `<div class="tuile"><b>${e(x[0])}${x[3] ? ` <i style="color:${x[3] === '▲' ? '#7A1F5C' : x[3] === '◆' ? '#8A5A00' : '#1F6F5C'}">${e(x[3])}</i>` : ''}</b><strong>${e(x[1])}</strong><span>${e(x[2] || '')}</span></div>`).join('')}</div>`;
  const puces = (l) => `<ul class="clair">${l.map((x) => `<li>${e(x)}</li>`).join('')}</ul>`;
  const titre = (ic, sur, t, s) => `<div class="tp">${V.icone(ic, 54)}<div><p class="sur">${e(sur)}${s ? st(s) : ''}</p><h2>${e(t)}</h2></div></div>`;
  const nomTheme = (c) => (E.T.themes.find((t) => t.code === c) || {}).nom || c;
  const suite = (n, t, avant) => `<div class="suite">${avant ? `<button type="button" class="bt d" data-aller="${avant}">Étape précédente</button>` : ''}<button type="button" class="bt p" data-aller="${n}">${e(t)}</button></div>`;

  /* ---------- 1. Ma commune ---------- */
  function vueCommune() {
    const P = A.D.P, T = E.T;
    return `<div class="accueil"><div><p class="sur">Étape 1</p><h2 class="grand">Quelle est votre commune ?</h2><p>Vous obtenez son diagnostic social, des cartes et des documents prêts à compléter. Vous pouvez aussi choisir une intercommunalité.</p>${message()}
      <label class="champ"><span>Nom ou code postal de la commune, ou nom de l’intercommunalité</span><input type="search" id="cherche" autocomplete="off" data-tuto="commune" value="${T ? e(T.nom) : ''}" aria-describedby="aide-c"></label><p class="pt" id="aide-c">${Object.keys(P.com).length} communes et ${Object.keys(P.int).length} intercommunalités : ${e(P.dep.nom)}. Pour un autre département, ouvrez le fichier qui porte son numéro.</p><ul class="res" id="resultats"></ul>
      ${T ? `<div class="encadre" data-tuto="choisie"><h3>${e(T.nom)}</h3><p>${T.interco ? T.membres.length + ' communes · ' : ''}${F.nombre(T.ind('pop') ? T.ind('pop').valeurs.COM : null)} habitants${T.epci ? ' · ' + e(T.epci.nom) : ''}</p><p class="pt">${T.interco ? 'Numéro Siren ' + e(T.code) + ' : c’est lui' : (T.po.length ? 'Code postal ' + e(A.D.postaux(T.po)) + ' · ' : '') + 'Code Insee ' + e(T.code) + ' : c’est ce numéro, propre à chaque commune,'} qui figure dans l’adresse de la page.</p>${T.f.ac.filter((x) => x[0] === 1 && /CCAS|CIAS/.test(x[1]) && /Confirmer|confirmer|Aucun/.test(x[1])).map((x) => `<p><b>À vérifier.</b> ${e(x[1])}</p>`).join('')}</div>
      <div class="deux"><label class="champ"><span>Au nom de qui ?</span><input type="text" id="auteur" maxlength="120" value="${e(E.p.auteur)}"></label><div class="champ"><span class="lab">Votre logo (facultatif)</span><div class="rang"><button type="button" class="bt d" id="logo">${E.p.logo ? 'Changer le logo' : 'Ajouter un logo'}</button>${E.p.logo ? `<img src="${E.p.logo.url}" alt="Logo choisi" style="max-height:44px;max-width:130px"><button type="button" class="bt d" id="sans-logo">Retirer</button>` : ''}</div></div></div>${suite(2, 'Découvrir le diagnostic')}` : ''}</div>
      <div><div class="affiche">${A.K.affiche(T, { largeur: 1000, hauteur: 560, y: T ? .74 : .5, etendue: T ? .9 : .9, nu: true })}</div><div class="gar"><div><b>Rien ne sort de votre poste.</b><br>L’outil fonctionne sans connexion. Vos chiffres ne sont envoyés à personne.</div><div><b>Sans intelligence artificielle.</b><br>Les phrases viennent de règles écrites, les mêmes pour toutes les communes.</div><div><b>Des données publiques datées.</b><br>Préparées le ${new Date(P.date + 'T12:00').toLocaleDateString('fr-FR')}. Chaque chiffre porte sa source.</div><div><b>Un point de départ.</b><br>L’analyse se construit ensuite avec les partenaires et les habitants.</div></div></div></div>`;
  }
  function chercher(q) {
    const u = $('resultats'); if (!u) return; u.innerHTML = '';
    if (A.D.cle(q).length < 1 || (E.T && q === E.T.nom)) return;
    const l = A.D.trouver(E.liste, q).slice(0, 30);
    u.innerHTML = l.length ? l.map((x) => `<li><button type="button" data-code="${e(x.code)}">${e(x.nom)}<small>${x.type === 'commune' ? (x.po.length ? e(A.D.postaux(x.po)) + ' · ' : '') + (x.par === 'insee' ? 'code Insee ' + e(x.code) + ' · ' : '') : 'intercommunalité · '}${F.nombre(x.hab)} hab.</small></button></li>`).join('') : '<li style="padding:12px 14px">Aucune commune ne correspond dans ce département.</li>';
  }
  function choisir(code) { E.T = A.D.territoire(code); E.p = A.PROJET.nouveau(E.T); E.vue = 'essentiel'; E.msg = null; E.modifie = false; dessiner(); toast(E.T.nom + ' : le diagnostic est prêt.'); const b = document.querySelector('[data-aller="2"].p'); if (b) b.focus(); }

  /* ---------- 2. Comprendre ---------- */
  const C = () => A.WORD.contexte(E.T, E.p);
  function blocLocal(c) {
    const v = A.PROJET.vue(E.T, E.p), r = v.rubriques(c), ph = v.phrasesLocales(c), o = v.observations(c), a = v.acteurs(c); if (!r.length && !o.length && !a.length) return `<p class="pt">Vous avez des chiffres ou des observations sur ce thème ? Ajoutez-les à l’étape 3.</p>`;
    return `<div class="encadre loc"><h3>Vos chiffres · donnée locale</h3>${r.length ? `<figure class="large">${V.local(r)}</figure>${puces(ph)}` : ''}${o.length ? `<h3>Ce que disent les acteurs du territoire</h3>${puces(o)}` : ''}${a.length ? `<h3>Acteurs ajoutés</h3>${puces(a.map((x) => x.nom + (x.type ? ' : ' + x.type : '')))}` : ''}</div>`;
  }
  function tableau(c) {
    const T = E.T, ep = !!T.epci, l = T.inds.filter((i) => i.theme === c && !(i.valeurs.COM === null && i.valeurs.DEP === null)), vv = (i, n) => e(F.valeur(i, i.valeurs[n], { unite: false }));
    return `<div class="tab" tabindex="0" role="region" aria-label="Tous les chiffres du thème"><table><caption>« Lecture » compare le territoire ${A.D.rep('à son département', 'à la France')}, dans le sens du besoin.</caption><thead><tr><th scope="col">Indicateur</th><th scope="col" class="n">${e(T.nom)}</th>${ep ? '<th scope="col" class="n">Interco.</th>' : ''}${T.sansDep ? '' : `<th scope="col" class="n">${e(T.dep.nom)}</th>`}<th scope="col" class="n">France</th><th scope="col">Lecture</th></tr></thead><tbody>${l.map((i) => `<tr><td title="${e(i.definition)}">${e(i.libelle)}${i.unite === '%' ? '' : ` <span class="pt">(${e(i.unite)})</span>`}</td><td class="n"><b>${vv(i, 'COM')}</b></td>${ep ? `<td class="n">${vv(i, 'EPCI')}</td>` : ''}${T.sansDep ? '' : `<td class="n">${vv(i, 'DEP')}</td>`}<td class="n">${vv(i, 'FR')}</td><td class="${i.sens && !i.faible ? i.classe || '' : ''}">${i.sens ? (i.faible ? 'Effectif faible' : A.CLASSES[i.classe] || '') : '<span class="pt">Contexte</span>'}</td></tr>`).join('')}</tbody></table></div>`;
  }
  function vueComprendre() {
    const T = E.T, v = A.PROJET.vue(T, E.p), Cx = C();
    const menu = `<nav class="menu" aria-label="Thèmes" data-tuto="themes"><button type="button" data-vue="essentiel" aria-current="${E.vue === 'essentiel'}">${V.icone('loupe', 26)}D’un coup d’œil</button>${T.themes.map((t) => { const s = A.STATUTS[t.s]; return `<button type="button" data-vue="${t.code}" aria-current="${E.vue === t.code}">${V.icone(t.code, 26)}${e(t.nom)}<span class="rep" style="color:${s[1]}" title="${e(s[0])}">${s[2]}<span class="evit">${e(s[0])}</span></span></button>`; }).join('')}</nav>`;
    let h;
    if (E.vue === 'essentiel') {
      const cent = V.centHabitants(T);
      h = titre('loupe', 'L’essentiel', T.nom + ' d’un coup d’œil') + `<div data-tuto="chiffres">${tuiles(T.f.cc)}</div>` + puces(E.p.resume) + (cent ? `<h3>Si ${e(T.nom)} comptait 100 habitants</h3><figure class="large">${cent}</figure>` : '') +
        `<h3>Dix thèmes, une lecture rapide</h3><p class="pt">Un repère signale un sujet à examiner ensemble : ce n’est pas un jugement.</p><div class="liste-th">${T.themes.map((t) => `<button type="button" data-vue="${t.code}">${V.icone(t.code, 38)}<span><b>${e(t.nom)}</b><small>${e(v.message(t.code))}</small><small style="color:${A.STATUTS[t.s][1]};font-weight:700">${A.STATUTS[t.s][2]} ${e(A.STATUTS[t.s][0])}</small></span></button>`).join('')}</div>`;
    } else {
      const t = T.themes.find((x) => x.code === E.vue), g = V.theme(T, t.code), m = A.K.carte(T, t.code, { logo: Cx.logo, auteur: Cx.aut });
      h = titre(t.code, t.nom, v.message(t.code), t.s) + tuiles(t.u) + `<div class="duo">${g ? `<figure>${g}${t.ng.length ? `<figcaption>n.d. = non disponible. ${e(t.ng.join(' '))}</figcaption>` : ''}</figure>` : ''}${m ? `<figure data-tuto="carte">${m}</figure>` : ''}</div><h3>En clair</h3>${puces(v.commentaires(t.code))}${blocLocal(t.code)}<div class="encadre prop"><h3>Propositions à débattre avec les habitants et les partenaires</h3><p class="pt">À garder, modifier ou écarter à l’étape 4.</p>${puces(v.questions(t.code))}</div>
        <details data-tuto="tableau"><summary>Tous les chiffres du thème</summary>${tableau(t.code)}${t.nt.length ? `<p><b>Pourquoi « n.d. » (non disponible) ?</b></p>${puces(t.nt)}` : ''}</details>${t.x.length ? `<details><summary>Pour aller plus loin : équipements, établissements, repères</summary>${t.x.map(([a, l]) => `<h3>${e(a)}</h3>${puces(l)}`).join('')}</details>` : ''}`;
    }
    return `<div class="colonnes">${menu}<section aria-live="off">${h}${suite(3, 'Ajouter nos propres chiffres', 1)}</section></div>`;
  }

  /* ---------- 3. Compléter ---------- */
  const annees = () => { const a = new Date().getFullYear(); return [a - 2, a - 1, a].map(String); };
  const optTh = (s) => E.T.themes.map((t) => `<option value="${t.code}"${t.code === s ? ' selected' : ''}>${e(t.nom)}</option>`).join('');
  function vueCompleter() {
    const p = E.p, ong = [['activite', 'Chiffres d’activité', p.rubriques.length], ['observations', 'Observations', Object.values(p.observations).reduce((a, l) => a + l.length, 0)], ['acteurs', 'Acteurs', p.acteurs.length], ['questionnaire', 'Questionnaire', p.questionnaire.length], ['quartiers', 'Quartiers', p.quartiers.length]];
    let h = '';
    if (E.onglet === 'activite') {
      const ans = annees(), par = Object.fromEntries(p.rubriques.map((r) => [r.id, r])), l = E.T.themes.map((t) => [t, A.RUBRIQUES.filter((r) => r.theme === t.code).concat(p.rubriques.filter((r) => r.libre && r.theme === t.code))]).filter(([, x]) => x.length);
      h = `<p>Remplissez seulement ce que vous connaissez, puis passez à la case suivante avec la touche Tab. Un total de 1 à 4 personnes sera écrit « moins de 5 » dans les documents.</p><div class="tab"><table class="saisie"><caption>Totaux par année</caption><thead><tr><th scope="col">Rubrique</th>${ans.map((a) => `<th scope="col" class="n">${a}</th>`).join('')}</tr></thead><tbody>${l.map(([t, rs]) => `<tr class="th"><td colspan="${ans.length + 1}">${e(t.nom)}</td></tr>` + rs.map((r) => `<tr><td id="r-${r.id}">${e(r.libelle)}${r.unite === '€' ? ' (€)' : ''}${r.libre ? ` <button type="button" class="bt d" data-oter="${r.id}" aria-label="Retirer ${e(r.libelle)}">Retirer</button>` : ''}</td>${ans.map((a) => `<td class="n"><input type="text" inputmode="decimal" data-r="${r.id}" data-a="${a}" aria-label="${e(r.libelle)}, ${a}" value="${par[r.id] && par[r.id].valeurs[a] !== undefined ? String(par[r.id].valeurs[a]).replace('.', ',') : ''}" style="text-align:right;min-width:90px"></td>`).join('')}</tr>`).join('')).join('')}</tbody></table></div>
        <div class="encadre"><h3>Ajouter une autre rubrique</h3><div class="deux"><label class="champ"><span>Ce que vous comptez</span><input type="text" id="lib" maxlength="120" placeholder="Paniers solidaires distribués"></label><label class="champ"><span>Thème</span><select id="lth">${optTh('revenus')}</select></label></div><p><label><input type="checkbox" id="lpers" checked> Ce total compte des personnes ou des foyers</label></p><button type="button" class="bt" id="lajout">Ajouter la rubrique</button></div>`;
    } else if (E.onglet === 'observations') h = `<p>Ce que disent les partenaires et les habitants, sans désigner personne.</p>${E.T.themes.map((t) => { const l = p.observations[t.code] || []; return l.length ? `<h3>${e(t.nom)}</h3><ul class="clair">${l.map((o, k) => `<li>${e(o)} <button type="button" class="bt d" data-oo="${t.code}" data-k="${k}">Retirer</button></li>`).join('')}</ul>` : ''; }).join('')}<div class="encadre"><h3>Ajouter une observation</h3><label class="champ"><span>Thème</span><select id="oth">${optTh('revenus')}</select></label><label class="champ"><span>Observation</span><textarea id="otx" maxlength="600" placeholder="Les demandes d’aide pour l’énergie arrivent désormais dès octobre."></textarea></label><button type="button" class="bt" id="oajout">Ajouter l’observation</button></div>`;
    else if (E.onglet === 'acteurs') h = `<p>Les associations, services et équipements qui manquent dans les données publiques.</p>${p.acteurs.length ? puces2(p.acteurs.map((a) => a.nom + (a.type ? ' : ' + a.type : '') + ' (' + nomTheme(a.theme) + ')'), 'acteurs') : ''}<div class="encadre"><h3>Ajouter une structure</h3><div class="deux"><label class="champ"><span>Nom de la structure</span><input type="text" id="anom" maxlength="120"></label><label class="champ"><span>Ce qu’elle fait</span><input type="text" id="atype" maxlength="80"></label></div><label class="champ"><span>Thème</span><select id="ath">${optTh('services')}</select></label><button type="button" class="bt" id="aajout">Ajouter la structure</button></div>`;
    else if (E.onglet === 'questionnaire') { const g = A.PROJET.vue(E.T, p).questionnaire; h = `<p>Le nombre de réponses à chaque question posée aux habitants. Le cahier de concertation contient un questionnaire prêt à imprimer.</p>${g.length ? `<figure class="large">${V.questionnaire(g)}</figure>` : ''}${p.questionnaire.length ? puces2(p.questionnaire.map((q) => q.question + ' → ' + q.reponse + ' : ' + (q.nombre > 0 && q.nombre < 5 ? 'moins de 5' : F.nombre(q.nombre))), 'questionnaire') : ''}<div class="encadre"><h3>Ajouter une réponse</h3><label class="champ"><span>Question</span><input type="text" id="qq" maxlength="200"></label><div class="deux"><label class="champ"><span>Réponse</span><input type="text" id="qr" maxlength="120"></label><label class="champ"><span>Nombre de personnes</span><input type="text" inputmode="numeric" id="qn"></label></div><button type="button" class="bt" id="qajout">Ajouter</button></div>`; }
    else h = `<p>Des totaux par quartier, si vous les connaissez.</p>${p.quartiers.length ? puces2(p.quartiers.map((q) => q.quartier + ' · ' + q.indicateur + ' : ' + (q.valeur > 0 && q.valeur < 5 && !/%|€/.test(q.unite) ? 'moins de 5' : F.nombre(q.valeur, Number.isInteger(q.valeur) ? 0 : 1)) + ' ' + q.unite), 'quartiers') : ''}<div class="encadre"><h3>Ajouter un chiffre</h3><div class="deux"><label class="champ"><span>Quartier</span><input type="text" id="zq" maxlength="80"></label><label class="champ"><span>Ce que vous comptez</span><input type="text" id="zi" maxlength="120"></label><label class="champ"><span>Total</span><input type="text" inputmode="decimal" id="zv"></label><label class="champ"><span>Unité</span><input type="text" id="zu" maxlength="30" placeholder="foyers"></label></div><button type="button" class="bt" id="zajout">Ajouter</button></div>`;
    return `<p class="sur">Étape 3</p><h2 class="grand">Ajoutez ce que vous seuls savez</h2><p>Les données publiques ne disent pas qui pousse la porte du CCAS. Cette étape est facultative, et vous pouvez y revenir quand vous voulez.</p>${message()}
      <div class="rang" style="margin:18px 0"><button type="button" class="bt" id="modele" data-tuto="modele">Télécharger le tableur à remplir</button><button type="button" class="bt p" id="importer" data-tuto="importer">Importer un tableur</button><span class="pt">Excel (.xlsx) ou CSV. Uniquement des totaux : un fichier avec des noms est refusé.</span></div>
      <div class="ong" role="tablist" aria-label="Types d’ajouts" data-tuto="saisie">${ong.map(([c, t, n]) => `<button type="button" role="tab" aria-selected="${E.onglet === c}" data-ong="${c}">${e(t)}${n ? ' (' + n + ')' : ''}</button>`).join('')}</div><section>${h}</section>${suite(4, 'Relire et choisir les sujets', 2)}`;
  }
  const puces2 = (l, quoi) => `<ul class="clair">${l.map((x, k) => `<li>${e(x)} <button type="button" class="bt d" data-liste="${quoi}" data-k="${k}" aria-label="Retirer : ${e(x)}">Retirer</button></li>`).join('')}</ul>`;

  /* ---------- 4. Relire et choisir ---------- */
  function vueRelire() {
    const p = E.p, T = E.T, deja = new Set(p.enjeux.map((x) => x.theme)), sig = A.LOCAL.signaux(p.rubriques).filter((x) => !deja.has(x.r.theme));
    return `<p class="sur">Étape 4</p><h2 class="grand">Relisez, corrigez, choisissez</h2><p>L’outil repère des écarts : il ne sait pas pourquoi ils existent. Gardez les sujets qui comptent pour vous et écrivez-les avec vos mots.</p>${message()}
      ${sig.length ? `<div class="encadre loc"><h3>Vos chiffres signalent aussi…</h3><ul class="clair">${sig.slice(0, 3).map((x) => `<li>${e(A.LOCAL.phrases(T, x.r)[0])} <button type="button" class="bt d" data-ajouter="${x.r.theme}">Ajouter le sujet « ${e(nomTheme(x.r.theme))} »</button></li>`).join('')}</ul></div>` : ''}
      <h3>Les sujets à mettre en débat</h3>${p.enjeux.length ? '' : `<p>${e(T.f.se || 'Aucun sujet pour l’instant.')}</p>`}
      <div data-tuto="sujets">${p.enjeux.map((x, k) => `<article class="sujet${x.garde ? '' : ' non'}"><header>${V.icone(x.theme, 42)}<b>${e(nomTheme(x.theme))}</b><label class="g"><input type="checkbox" data-s="${k}" data-ch="garde"${x.garde ? ' checked' : ''}> Garder ce sujet</label></header><label class="champ"><span>Titre</span><input type="text" data-s="${k}" data-ch="titre" maxlength="200" value="${e(x.titre)}"></label><label class="champ"><span>Constats (un par ligne)</span><textarea data-s="${k}" data-ch="constats" rows="4">${e(x.constats.join('\n'))}</textarea></label><div class="deux"><label class="champ"><span>Propositions à débattre (une par ligne)</span><textarea data-s="${k}" data-ch="questions" rows="4">${e(x.questions.join('\n'))}</textarea></label><label class="champ"><span>Piste à discuter</span><textarea data-s="${k}" data-ch="piste" rows="4">${e(x.piste)}</textarea></label></div></article>`).join('')}</div>
      <div class="rang"><label for="nth">Ajouter un sujet :</label><select id="nth" style="width:auto">${T.themes.filter((t) => !deja.has(t.code)).map((t) => `<option value="${t.code}">${e(t.nom)}</option>`).join('')}</select><button type="button" class="bt" id="najout"${deja.size === T.themes.length ? ' disabled' : ''}>Ajouter</button></div>
      <h3>Ce qu’il faut retenir</h3><label class="champ"><span>Résumé (une phrase par ligne)</span><textarea id="resume" rows="7">${e(p.resume.join('\n'))}</textarea></label>
      <details><summary>Corriger le titre et les phrases d’un thème</summary>${T.themes.map((t) => `<div class="deux"><label class="champ"><span>${e(t.nom)} : titre</span><input type="text" data-mt="${t.code}" maxlength="200" value="${e(p.messages[t.code] || t.t)}"></label><label class="champ"><span>${e(t.nom)} : phrases (une par ligne)</span><textarea data-ct="${t.code}" rows="4">${e((p.commentaires[t.code] || t.p).join('\n'))}</textarea></label></div>`).join('')}</details>
      <details><summary>Les partenaires à inviter</summary><label class="champ"><span>Un partenaire par ligne</span><textarea id="partenaires" rows="12">${e(p.partenaires.join('\n'))}</textarea></label></details>
      <div class="encadre" data-tuto="relu"><label><input type="checkbox" id="relu"${p.relu ? ' checked' : ''}> <b>J’ai relu ces textes avec les personnes concernées.</b></label><p class="pt">Tant que cette case n’est pas cochée, les documents portent « Version de travail ».</p></div>${suite(5, 'Télécharger les documents', 3)}`;
  }

  /* ---------- 5. Télécharger ---------- */
  const DOCS = [
    ['synthese', 'Synthèse pour les élus', 'Une feuille recto verso : les chiffres clés, les sujets à débattre, une carte.', 'Word', 'synthese elus.docx', (c) => A.WORD.synthese(c)],
    ['rapport', 'Rapport complet', 'Une page illustrée par thème, les pistes, et tous les tableaux en annexe avec le projet de délibération.', 'Word', 'rapport complet.docx', (c) => A.WORD.rapport(c)],
    ['cahier', 'Cahier de concertation', 'Déroulé de séance, fiches à débattre, guide d’entretien et questionnaire à imprimer.', 'Word', 'cahier de concertation.docx', (c) => A.WORD.concertation(c)],
    ['diapos', 'Présentation', 'Pour le conseil d’administration : une diapositive par sujet, avec les notes de l’orateur.', 'PowerPoint', 'presentation CA.pptx', (c) => A.DIAPO.presentation(c)],
    ['completer', 'Ce qu’il reste à compléter', 'La liste des vérifications et des chiffres à réunir, par priorité.', 'Word', 'a completer.docx', (c) => A.WORD.completer(c)],
    ['donnees', 'Toutes les données', 'Les indicateurs, vos chiffres, les équipements et les sources.', 'Excel', 'donnees.xlsx', (c) => A.TAB.donnees(c)],
  ];
  function vueTelecharger() {
    const p = E.p, a = []; if (!p.relu) a.push('Les textes n’ont pas été relus : les documents porteront « Version de travail ».'); if (!p.rubriques.length && !Object.keys(p.observations).length) a.push('Aucun chiffre ni observation de la commune : l’analyse ne contient que des données publiques.'); if (!p.enjeux.some((x) => x.garde)) a.push('Aucun sujet n’est retenu : les documents renverront à la concertation.');
    return `<p class="sur">Étape 5</p><h2 class="grand">Vos documents</h2><p>Tous s’ouvrent et se modifient normalement, dans Word, PowerPoint, Excel ou LibreOffice.</p>${message()}${a.length ? `<div class="msg info"><b>Avant de diffuser</b>${puces(a)}</div>` : ''}<div class="rang" style="margin:18px 0 26px"><button type="button" class="bt p" id="tout" data-tuto="tout">Tout télécharger en une fois (.zip)</button><span class="pt">Environ une minute.</span></div>
      <div class="docs" data-tuto="documents">${DOCS.map(([c, t, d, f]) => `<article class="doc"><h3>${e(t)}</h3><p>${e(d)}</p><button type="button" class="bt" data-doc="${c}">Télécharger (${f})</button></article>`).join('')}</div>
      <div class="encadre"><h3>Et ensuite ?</h3>${puces(['Enregistrez votre travail avec le bouton en haut : vous pourrez le reprendre ou le transmettre à un collègue.', 'Organisez la concertation avec le cahier, puis revenez saisir ce qui s’est dit.', 'Présentez le rapport au conseil d’administration avant le 31 décembre 2027.'])}</div>${`<div class="suite"><button type="button" class="bt d" data-aller="4">Étape précédente</button></div>`}`;
  }
  async function produire(bouton, f) { const b = bouton.textContent; E.msg = null; bouton.disabled = true; bouton.textContent = 'Préparation en cours…'; await new Promise((r) => setTimeout(r, 30)); try { await f(); } catch (err) { erreur(err); return; } bouton.disabled = false; bouton.textContent = b; }

  /* ---------- ensemble ---------- */
  function dessiner() {
    $('etapes').innerHTML = ETAPES.map(([n, t]) => `<button type="button" data-aller="${n}"${E.etape === n ? ' aria-current="step"' : ''}${n > 1 && !E.T ? ' disabled' : ''}><b>${n}</b>${t}</button>`).join('');
    $('contenu').innerHTML = [vueCommune, vueComprendre, vueCompleter, vueRelire, vueTelecharger][E.etape - 1]();
    $('enregistrer').disabled = !E.T; $('ou').textContent = 'Analyse des besoins sociaux · ' + (E.T ? E.T.nom + ' · ' : '') + A.D.P.dep.nom;
  }
  function aller(n) { E.etape = n; E.msg = null; dessiner(); window.scrollTo(0, 0); $('contenu').focus({ preventScroll: true }); }
  const lignes = (s) => s.split('\n').map((x) => x.trim()).filter(Boolean);
  /** Texte libre : refusé s'il semble désigner une personne (RG-06). */
  function propre(champ) { const f = A.CONF.texte(champ.value); champ.classList.toggle('err', !!f); champ.setAttribute('aria-invalid', f ? 'true' : 'false'); let m = champ.parentNode.querySelector('.msg'); if (m) m.remove(); if (!f) return true; m = document.createElement('div'); m.className = 'msg ko'; m.setAttribute('role', 'alert'); m.textContent = 'Ce texte semble contenir ' + f.quoi + '. Il n’est pas enregistré : décrivez la situation sans désigner personne. (E-TEXTE-01)'; champ.parentNode.append(m); return false; }
  function saisie(el) {
    const p = E.p, d = el.dataset;
    if (d.r) {
      const v = A.LOCAL.lire(el.value), vide = el.value.trim() === ''; el.classList.toggle('err', !vide && (v === null || v < 0)); if (!vide && (v === null || v < 0)) { toast('Écrivez un nombre, sans texte.'); return; }
      let r = p.rubriques.find((x) => x.id === d.r); if (!r) { if (vide) return; r = { ...A.RUBRIQUES.find((x) => x.id === d.r), valeurs: {} }; p.rubriques.push(r); }
      if (vide) delete r.valeurs[d.a]; else r.valeurs[d.a] = v; if (!Object.keys(r.valeurs).length && !r.libre) p.rubriques = p.rubriques.filter((x) => x !== r); change();
    } else if (d.s !== undefined) { const x = p.enjeux[+d.s]; if (d.ch === 'garde') { x.garde = el.checked; el.closest('.sujet').classList.toggle('non', !el.checked); } else { if (!propre(el)) return; x[d.ch] = d.ch === 'constats' || d.ch === 'questions' ? lignes(el.value) : el.value.trim(); } change(); }
    else if (d.mt) { if (propre(el)) { p.messages[d.mt] = el.value.trim() || E.T.f.th[d.mt].t; change(); } } else if (d.ct) { if (propre(el)) { p.commentaires[d.ct] = lignes(el.value); change(); } }
    else if (el.id === 'resume' || el.id === 'partenaires') { if (propre(el)) { p[el.id] = lignes(el.value); change(); } } else if (el.id === 'auteur') { p.auteur = el.value.trim().slice(0, 120); change(); } else if (el.id === 'relu') { p.relu = el.checked; change(); toast(el.checked ? 'La mention « Version de travail » est retirée des documents.' : 'Les documents porteront « Version de travail ».'); }
  }
  const garder = (id) => { const el = $(id), v = el.value.trim(); if (!v) { toast('Remplissez d’abord le champ.'); el.focus(); return null; } return propre(el) ? v : null; };
  function ajouter(id) {
    const p = E.p; let ok = false;
    if (id === 'lajout') { const l = garder('lib'); if (l) { const i = 'libre_' + A.D.cle(l).replace(/ /g, '_').slice(0, 40); if (!p.rubriques.some((r) => r.id === i)) p.rubriques.push({ id: i, libre: true, theme: $('lth').value, libelle: l, unite: '', personnes: $('lpers').checked, lien: [], valeurs: {} }); ok = 'Rubrique ajoutée : saisissez ses totaux dans le tableau.'; } }
    else if (id === 'oajout') { const o = garder('otx'), t = $('oth').value; if (o) { (p.observations[t] = p.observations[t] || []).push(o); ok = 'Observation ajoutée.'; } }
    else if (id === 'aajout') { const n = garder('anom'); if (n && propre($('atype'))) { p.acteurs.push({ nom: n, type: $('atype').value.trim(), theme: $('ath').value, commune: '' }); ok = 'Structure ajoutée.'; } }
    else if (id === 'qajout') { const q = garder('qq'), r = q && garder('qr'), n = A.LOCAL.lire($('qn').value); if (q && r) { if (n === null || n < 0) toast('Écrivez le nombre de personnes.'); else { p.questionnaire.push({ question: q, reponse: r, nombre: n }); ok = 'Réponse ajoutée.'; } } }
    else if (id === 'zajout') { const q = garder('zq'), i = q && garder('zi'), v = A.LOCAL.lire($('zv').value); if (q && i) { if (v === null || v < 0) toast('Écrivez un nombre.'); else { p.quartiers.push({ quartier: q, indicateur: i, valeur: v, unite: $('zu').value.trim() }); ok = 'Chiffre ajouté.'; } } }
    if (ok) { change(); dessiner(); toast(ok); }
  }
  function ajouterSujet(c) { const x = A.PROJET.enjeu(E.T, c, null), l = A.PROJET.vue(E.T, E.p).phrasesLocales(c).slice(0, 2); x.constats = l.map((s) => 'Donnée locale. ' + s).concat(x.constats).slice(0, 4); E.p.enjeux.push(x); change(); dessiner(); toast('Sujet ajouté en bas de la liste.'); }
  async function importer(f) {
    try {
      const feuilles = await A.TAB.lire(f), essai = A.PROJET.copie(E.p), r = A.TAB.importer(feuilles, essai), n = r.ajouts, mots = [['rubriques', 'rubrique d’activité', 'rubriques d’activité'], ['questionnaire', 'réponse', 'réponses'], ['quartiers', 'chiffre de quartier', 'chiffres de quartier'], ['acteurs', 'structure', 'structures'], ['observations', 'observation', 'observations']];
      E.p = essai; change(); E.msg = { type: 'ok', titre: 'Votre tableur est importé', texte: mots.filter(([k]) => n[k]).map(([k, s, m]) => n[k] + ' ' + (n[k] > 1 ? m : s)).join(', ') + '. Vérifiez les chiffres ci-dessous.', liste: r.alertes }; dessiner();
    } catch (err) { erreur(err); }
  }
  async function reprendre(f) {
    try { if (f.size > 20e6) throw new Error('E-REPRISE-01'); let o; try { o = JSON.parse(await f.text()); } catch (x) { throw Object.assign(new Error('E-REPRISE-01'), { cause: x }); }
      const p = A.PROJET.relire(o); E.p = p; E.T = A.D.territoire(o.code); E.etape = 2; E.vue = 'essentiel'; E.modifie = false; E.msg = null; dessiner(); toast('Travail repris : ' + E.T.nom + '.'); } catch (err) { if (err.dep) err.detail = 'Département du fichier : ' + err.dep + '.'; if (!E.T) E.etape = 1; erreur(err); }
  }
  async function prendreLogo(f) {
    try { if (!/^image\/(png|jpeg)$/.test(f.type) || f.size > 2e6) throw new Error('E-LOGO-01'); const u = await new Promise((ok, ko) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => ko(new Error('E-LOGO-01')); r.readAsDataURL(f); }), i = new Image(); i.src = u; try { await i.decode(); } catch (x) { throw Object.assign(new Error('E-LOGO-01'), { cause: x }); } E.p.logo = { url: u, l: i.naturalWidth, h: i.naturalHeight }; change(); dessiner(); toast('Logo ajouté aux documents et aux cartes.'); } catch (err) { erreur(err); }
  }
  function clic(ev) {
    const b = ev.target.closest('button'); if (!b || !document.body.contains(b)) return; const d = b.dataset;
    if (d.aller) aller(+d.aller); else if (d.code) choisir(d.code); else if (d.vue) { E.vue = d.vue; dessiner(); window.scrollTo(0, 0); const m = document.querySelector('.menu [aria-current=true]'); if (m) m.focus({ preventScroll: true }); } else if (d.ong) { E.onglet = d.ong; E.msg = null; dessiner(); document.querySelector(`[data-ong="${d.ong}"]`).focus(); }
    else if (d.oter) { E.p.rubriques = E.p.rubriques.filter((r) => r.id !== d.oter); change(); dessiner(); } else if (d.oo) { E.p.observations[d.oo].splice(+d.k, 1); if (!E.p.observations[d.oo].length) delete E.p.observations[d.oo]; change(); dessiner(); } else if (d.liste) { E.p[d.liste].splice(+d.k, 1); change(); dessiner(); } else if (d.ajouter) ajouterSujet(d.ajouter);
    else if (d.doc) { const x = DOCS.find((y) => y[0] === d.doc); produire(b, async () => telecharger(await x[5](C()), nomFichier(x[4]))); }
    else if (b.id === 'tout') produire(b, async () => { const z = new window.BIB.JSZip(), c = C(); for (const [i, x] of DOCS.entries()) { b.textContent = 'Document ' + (i + 1) + ' sur ' + DOCS.length + '…'; z.file(nomFichier(x[4]), await x[5](c)); } z.file(nomFichier('travail.json').replace(/^ABS /, 'Mon ABS '), JSON.stringify(E.p)); telecharger(await z.generateAsync({ type: 'blob' }), nomFichier('documents.zip')); });
    else if (b.id === 'modele') produire(b, async () => telecharger(await A.TAB.modele(E.T, E.p), nomFichier('nos chiffres a remplir.xlsx')));
    else if (b.id === 'importer') $('fichier-tableur').click(); else if (b.id === 'reprendre') $('fichier-travail').click(); else if (b.id === 'logo') $('fichier-logo').click(); else if (b.id === 'sans-logo') { E.p.logo = null; change(); dessiner(); }
    else if (b.id === 'enregistrer') { telecharger(new Blob([JSON.stringify({ ...E.p, version: APP_VERSION, enregistre: new Date().toISOString() })], { type: 'application/json' }), nomFichier('travail.json').replace(/^ABS /, 'Mon ABS ')); E.modifie = false; } else if (b.id === 'najout') ajouterSujet($('nth').value); else if (/ajout$/.test(b.id)) ajouter(b.id);
  }
  async function demarrer() {
    const z = await window.BIB.JSZip.loadAsync($('paquet').textContent.trim(), { base64: true }); A.D.charger(JSON.parse(await z.file('donnees.json').async('string'))); E.liste = A.D.liste(); $('paquet').textContent = '';
    const P = A.D.P, m = A.PROJET.ageMois(P.date); if (m > 15) $('perime').innerHTML = `<div class="bandeau" role="status"><b>Ces données ont ${m} mois.</b> Demandez une version plus récente avant de présenter votre analyse.</div>`;
    $('pied').textContent = 'ABS autonome ' + APP_VERSION + ' · données publiques préparées le ' + new Date(P.date + 'T12:00').toLocaleDateString('fr-FR') + ' · ' + (P.credit || '');
    document.addEventListener('click', clic); document.addEventListener('change', (ev) => { const el = ev.target; if (el.type === 'file') { const f = el.files[0]; el.value = ''; if (f) (el.id === 'fichier-tableur' ? importer : el.id === 'fichier-logo' ? prendreLogo : reprendre)(f); } else if (E.p) saisie(el); });
    document.addEventListener('input', (ev) => { if (ev.target.id === 'cherche') chercher(ev.target.value); }); window.addEventListener('beforeunload', (ev) => { if (E.modifie) { ev.preventDefault(); ev.returnValue = ''; } });
    { const c = location.hash.slice(1); if (/^(\d{9}|\d[\dAB]\d{3})$/.test(c) && A.D.territoire(c)) { E.T = A.D.territoire(c); E.p = A.PROJET.nouveau(E.T); } }
    dessiner(); if (A.aide) A.aide(APP_VERSION, { aller, choisirExemple() { if (!E.T) choisir(E.liste.filter((x) => x.type === 'commune').sort((a, b) => Math.abs(a.hab - 2500) - Math.abs(b.hab - 2500))[0].code); }, vue(v) { E.vue = v; dessiner(); } });
  }
  A.APPLI = { E, importer, ERREURS };
  demarrer().catch((err) => { console.error(err); $('contenu').innerHTML = '<div class="msg ko" role="alert"><b>L’outil n’a pas pu s’ouvrir.</b><br>Utilisez une version récente d’Edge, de Firefox ou de Chrome. Si le problème continue, téléchargez à nouveau le fichier.</div>'; });
})(globalThis.ABS = globalThis.ABS || {});
