# Composants — abs-autonome

Version documentée : 1.2.0

Les trois bibliothèques sont embarquées dans chaque fichier (`src/bibliotheques/bibliotheques.min.js`), refaites à partir de `build/bibliotheques/`. Projets libres sans date de fin publiée : on suit leurs versions et les alertes de sécurité à chaque mise à jour annuelle. `image-size`, dépendance de pptxgenjs, n'est pas embarquée ; elle est fixée à une version corrigée.

| Composant | Version | Rôle | Fin de support | Source de la date |
|---|---|---|---|---|
| docx (bibliothèque embarquée) | 9.16.2 | documents Word | sans date publiée (projet actif) | https://github.com/dolanmiu/docx |
| pptxgenjs (bibliothèque embarquée) | 4.0.0 | présentation PowerPoint | sans date publiée (projet actif) | https://github.com/gitbrent/PptxGenJS |
| jszip (bibliothèque embarquée) | 3.10.1 | lecture et écriture des fichiers Excel et des archives | sans date publiée (projet stable) | https://github.com/Stuk/jszip |

Le module « Prise en main » (visite guidée, guide, assistant) fait partie de ce dossier. Licences : `src/bibliotheques/LICENCES.txt`, reprises dans chaque fichier.

Pour fabriquer seulement (absents de l'outil livré) : Python 3 ; esbuild 0.28.2 ; duckdb pour préparer les données.
