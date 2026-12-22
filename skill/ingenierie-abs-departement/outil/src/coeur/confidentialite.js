/* RG-06 : seuls des totaux entrent dans l'outil. Tout ce qui ressemble à une donnée de personne est refusé, avec une explication. */
(function (A) {
  'use strict';
  const COLONNES = [
    [/^(nom|noms|nom de famille|nom d.?usage|nom de naissance|pr[ée]noms?|nom et pr[ée]nom.*|identit[ée]|b[ée]n[ée]ficiaire|usager|allocataire|demandeur|patient)$/i, 'un nom de personne'],
    [/(date|ann[ée]e|lieu) de naissance|^n[ée]\(?e?\)? le|^ddn$|^[âa]ge$/i, 'une date de naissance ou un âge individuel'],
    [/^(adresse|adresse postale|rue|voie|domicile)$/i, 'une adresse'],
    [/(t[ée]l[ée]phone|portable|^t[ée]l\.?$|courriel|e-?mail|^mail$)/i, 'un numéro de téléphone ou une adresse électronique'],
    [/(s[ée]curit[ée] sociale|^nir$|num[ée]ro (d.)?allocataire|n° ?(d.)?allocataire|matricule|num[ée]ro de dossier|n° ?(de )?dossier|iban|^rib$)/i, 'un numéro qui identifie une personne'],
  ];
  const VALEURS = [
    [/[\w.+-]+@[\w-]+\.[a-z]{2,}/i, 'une adresse électronique'],
    [/(^|[^\d])0[1-9]([ .-]?\d{2}){4}(?!\d)/, 'un numéro de téléphone'],
    [/(^|[^\d])[12][ .]?\d{2}[ .]?(0[1-9]|1[0-2]|[2-9]\d)[ .]?(\d{2}|2[AB])[ .]?\d{3}[ .]?\d{3}([ .]?\d{2})?(?!\d)/i, 'un numéro de sécurité sociale'],
    [/\bFR\d{2}([ ]?[A-Z0-9]{4}){5}/i, 'un numéro de compte bancaire'],
    [/\b(M\.|Mr\.?|Mme|Mlle|Monsieur|Madame|Mademoiselle)\s+(?!le |la |les |l’|l'|du |de )[A-ZÉÈÀÎÔ][\wÀ-ÿ'’-]+/, 'le nom d’une personne'],
    [/\bn[ée]e? le \d/i, 'une date de naissance'],
  ];
  /** Premier motif trouvé dans un texte libre, ou null. */
  function texte(s) {
    for (const [r, quoi] of VALEURS) { const m = String(s || '').match(r); if (m) return { quoi, extrait: m[0].trim().slice(0, 4) + '…' }; }
    return null;
  }
  /** Examine un tableau (lignes de cellules) : { quoi, ou } si une donnée de personne est repérée, sinon null. */
  function tableau(lignes) {
    for (let i = 0; i < Math.min(lignes.length, 12); i++) {
      for (const c of lignes[i]) {
        const t = String(c ?? '').trim();
        if (t.length < 40) for (const [r, quoi] of COLONNES) if (r.test(t)) return { quoi, ou: 'la colonne « ' + t + ' »' };
      }
    }
    for (let i = 0; i < lignes.length; i++) for (const c of lignes[i]) {
      const f = typeof c === 'string' ? texte(c) : null;
      if (f) return { quoi: f.quoi, ou: 'la ligne ' + (i + 1) };
    }
    const jours = lignes.map((l) => l.filter((c) => /^\d{1,2}[/.-]\d{1,2}[/.-](19|20)\d{2}$/.test(String(c ?? '').trim())).length).filter(Boolean).length;
    if (jours >= 5) return { quoi: 'une date précise par ligne : cela ressemble à une liste de personnes ou de dossiers', ou: jours + ' lignes' };
    return null;
  }
  A.CONF = { texte, tableau };
})(globalThis.ABS = globalThis.ABS || {});
