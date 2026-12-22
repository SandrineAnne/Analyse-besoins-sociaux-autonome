# Quel livrable pour quel lecteur

| Besoin | Livrable | Format | Option `--formats` |
|---|---|---|---|
| Présenter au conseil d'administration, garder la version de référence | Rapport complet : mode d'emploi, l'essentiel (chiffres clés, « si la commune comptait 100 habitants », dix thèmes d'un regard, sujets à débattre), une page illustrée par thème (chiffres, graphique, carte, « En clair », propositions à débattre), pistes, partenaires ; tous les tableaux, définitions, sources et le projet de délibération en annexe | Word modifiable + PDF | `rapport`, `pdf` |
| Informer les élus vite | Synthèse recto verso illustrée : 8 chiffres clés, ce qu'il faut retenir, sujets à débattre, pistes, une carte, calendrier | Word + PDF | `synthese`, `pdf` ou `pdf-synthese` (PDF de la synthèse et du cahier de concertation, plus rapide pour un lot) |
| Présenter en séance | Présentation : chiffres clés, une diapositive par enjeu avec son graphique, prochaines étapes, sources | PowerPoint | `pptx` |
| Savoir ce qu'il reste à faire | Fiche « à compléter » : actions par priorité (indispensable, utile, pour aller plus loin), qui, pourquoi ; reprise en annexe D du rapport | Word | `completer` |
| Animer les échanges avec partenaires et habitants | Cahier de concertation : déroulé de séance, une fiche par thème à projeter ou à imprimer (visuel, constats simples, questions, lignes à remplir), questionnaire habitants anonyme, liste des partenaires | Word + PDF | `concertation` |
| Publier ou diffuser largement | Page web autonome (aucune connexion requise) : navigation par thème, graphiques avec info-bulles, tableaux, sources | HTML | `html` |
| Réutiliser les données (tableur, Grist, observatoire, ABS suivante) | Toutes les valeurs, numérateurs, dénominateurs, écarts, sources ; équipements ; établissements scolaires | Excel, CSV (séparateur `;`), JSON | `xlsx`, `csv` |

Par défaut, tout est produit. Les noms de fichiers suivent « ABS <Commune> - <livrable> ».

## Personnaliser
- **Couleur principale** : `--accent 1B3A6B` (code hexadécimal). Pour un document de l'organisation, reprendre sa charte (`organisation.json`, clé `couleurs`) ; pour un document du CCAS, garder une couleur neutre.
- **Mention d'appui** : champ `mention` de `redaction.json`, ou `appui.json` pour un kit préparé par un organisme d'appui (actions, données à demander, mode d'emploi) : voir `references/appui.md`.
- **Auteur** : champ `auteur` (« CCAS de … », « CIAS de … »).
- **Propositions et pistes types** : `scripts/abs_kit/contenus.py`, à adapter aux dispositifs locaux.
- **PDF** : produit si LibreOffice est installé ; sinon, ouvrir le .docx et l'enregistrer en PDF.

## Contrôles avant remise
1. `abs.py verifier` : zéro nombre introuvable.
2. La synthèse tient sur une feuille recto verso.
3. Chaque thème tient sur une page, les graphiques et cartes sont lisibles, les tableaux ne débordent pas.
4. Chaque « n.d. » est suivi de sa raison.
5. La mention « Version de travail » n'apparaît plus si la rédaction a été relue.
