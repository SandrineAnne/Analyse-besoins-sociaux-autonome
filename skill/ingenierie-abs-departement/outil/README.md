# ABS autonome — code de l'outil

Version : 1.2.0

Page HTML sans serveur, assemblée en un fichier par département. Mode d'emploi pour fabriquer : `../references/outil-autonome.md`.

- `src/coeur/` : règles métier (aucune interface) ; `src/ui/` : écrans, graphiques, cartes ; `src/documents/` : Word, Excel, PowerPoint ; `src/prise-en-main/` : visite, guide, assistant sans IA.
- `build/assembler.py` : assemble page, code, bibliothèques et données.
- `tests/` : un test par règle, parcours dans un navigateur. Le paquet d'essai est un extrait de données publiques ; les chiffres « de la commune » y sont inventés.
- `SPEC.md` : ce que fait l'outil. Toute évolution commence là.
- `docs/` : composants, formats d'entrée, décisions, accessibilité, réponses du support.
