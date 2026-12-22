# Avant de diffuser

Liste à passer avec votre service informatique, votre DPO et la direction concernée. Elle ne remplace pas leur avis.

- **Données personnelles.** Les scripts n'utilisent que des totaux publics. L'outil refuse les fichiers qui ressemblent à une liste de personnes et écrit « moins de 5 » pour les petits totaux. Ce filtre aide, il ne garantit pas tout : le rappeler aux communes.
- **Annuaires publics.** Certains fichiers sources (professionnels de santé, structures) contiennent des noms. Seuls des effectifs et des noms d'établissements sont repris. Ne pas publier les fichiers bruts.
- **Sécurité.** Chaque fichier interdit au navigateur toute connexion. Trois bibliothèques embarquées, versions figées (`outil/docs/composants.md`). Relancer `npm audit` dans `outil/build/bibliotheques` à chaque mise à jour.
- **Accessibilité.** Obligation RGAA pour un organisme public : l'outil affiche « non conforme » faute d'audit. Prévoir un contact et une autre façon d'obtenir les documents.
- **Actions du département.** Uniquement ce qui est public, validé par les directions.
- **Droit.** Relire les articles cités dans `cadre-legal.md` avant chaque campagne.
- **Licences.** Garder `LICENSE` et `outil/src/bibliotheques/LICENCES.txt`. Citer les sources (Licence ouverte 2.0).
- **IA.** Si un assistant relit les textes, un humain valide avant diffusion. Rien d'autre que le premier jet, public, ne lui est transmis.
