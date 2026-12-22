# Rédiger l'ABS

Lecteurs : élus du conseil d'administration, partenaires, parfois habitants. Ils connaissent la commune, pas les statistiques. Ils doivent comprendre chaque page d'un coup d'œil.

## Règles d'écriture
- **Titres qui énoncent le message** : « La pauvreté touche un habitant sur quatre » plutôt que « Revenus ».
- Phrases courtes, une idée par phrase, termes techniques définis à leur première apparition (taux de pauvreté, APL, IPS, quotient familial).
- **Chaque chiffre a sa comparaison** (département, et France si utile) et son millésime dans le tableau ou la source.
- Arrondir comme les données (1 décimale pour les %) ; ne pas recalculer à la main : si un rapport est utile (« un sur quatre »), il doit découler d'un chiffre présent.
- **Croiser** : un enjeu rassemble plusieurs indicateurs qui racontent la même chose (bas revenus + chômage des jeunes + absence de diplôme → insertion des jeunes).
- **Nuancer** : un écart est un signal. Écrire « plus fréquent qu'ailleurs », « à examiner avec », jamais « la commune est pauvre » ni « les habitants sont ».
- Pas de jugement sur des groupes, pas de mention d'origine, de nationalité ou de quartier stigmatisé ; un QPV se nomme par son nom officiel, sans qualificatif.
- Les **points d'appui** (offre de soins, accueil du jeune enfant, emploi…) méritent autant de place que les fragilités.
- Les **pistes** sont « à discuter » avec les partenaires, formulées comme des orientations de travail, jamais comme des décisions.
- Les données manquantes se disent : « non diffusé pour la commune (secret statistique) ».

## Format de `redaction.json`
```json
{
  "titre": "Analyse des besoins sociaux de <Commune>",
  "sous_titre": "Diagnostic sociodémographique · mandat 2026-2032",
  "resume": ["5 à 7 phrases, la plus importante d'abord"],
  "enjeux": [
    {"theme": "revenus", "titre": "Titre-message",
     "constats": ["Phrase chiffrée 1.", "Phrase chiffrée 2."],
     "questions": ["Proposition à débattre, à l’infinitif : « Recenser les freins… »"],
     "piste": "Piste à discuter."}
  ],
  "atouts": ["Point d'appui chiffré."],
  "themes": {"<code thème>": {"message": "Titre-message du thème", "commentaire": ["2 ou 3 phrases"]}},
  "pistes": [{"theme": "revenus", "texte": "…"}],
  "partenaires": ["…"],
  "questions": {"<code thème>": ["…"]},
  "qualitatif": ["Observation de terrain anonyme, avec sa source (ex. : « selon les associations caritatives, … »)"],
  "auteur": "CCAS de <Commune>",
  "mention": "Réalisé avec l'appui de … (facultatif)",
  "statut": "relu"
}
```
Codes des thèmes : `demo`, `menages`, `revenus`, `insertion`, `logement`, `enfance`, `age`, `sante`, `services`.

Tant que `statut` commence par « premier jet », les documents portent la mention « Version de travail ». Le passer à « relu » une fois la rédaction relue et vérifiée (`abs.py verifier` sans alerte).

## Exemple de passage du premier jet à la version relue
Premier jet : « La pauvreté et les bas revenus sont plus présents qu'ailleurs (taux de pauvreté : 26,0 %, contre 15,0 % dans le département). »
Version relue : « Un habitant sur quatre vit sous le seuil de pauvreté (26,0 %, contre 15,0 % dans le département) ; un allocataire de la CAF sur cinq a de très bas revenus. »
Le « un sur quatre » et le « un sur cinq » découlent des chiffres 26,0 % et 20,6 % présents dans les données.
