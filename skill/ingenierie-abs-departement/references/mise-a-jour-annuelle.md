# Mise à jour annuelle

Responsable : le référent des données. Quand : en septembre ou octobre, après la publication des revenus (Filosofi) et du recensement. Sans mise à jour, l'outil prévient l'utilisateur au bout de quinze mois.

Durée machine constatée le 22/12/2026 : dix minutes de téléchargement (1,1 Go), autant pour les fichiers complémentaires la première fois (santé, établissements, insertion : environ 1 Go), trois minutes de calcul, trente secondes d'assemblage. Prévoir surtout du temps pour les contrôles.

## Les gestes
1. Choisir un dossier **vide** pour l'année : `export ABS_NATIONAL=/chemin/abs-2027`, puis `export ABS_CACHE=$ABS_NATIONAL/cache` pour ne pas réutiliser les fichiers de l'an dernier.
2. `python3 scripts/national/telecharger.py` : relancer jusqu'à ce qu'aucune ligne n'affiche « ÉCHEC ».
3. `python3 scripts/national/preparer.py --organisation organisation.json` : un paquet par département.
4. `python3 scripts/national/controler.py --avant <paquets de l'an dernier>` : lire le rapport.
5. `python3 outil/build/assembler.py --donnees "$ABS_NATIONAL/paquets" --organisation organisation.json --sortie <dossier>`.
6. Ouvrir trois communes (petite, moyenne, grande) et produire tous les documents.
7. Augmenter la version, compléter le CHANGELOG, déposer les fichiers.

## Ce qu'il faut regarder
- **Une source a changé de nom ou de format** : le téléchargement ou le calcul s'arrête en la nommant. Corriger dans `telecharger.py`, jamais à la main dans les données.
- **Un indicateur a disparu** : le rapport de contrôle le dit. Chercher pourquoi avant de publier.
- **Une valeur bouge beaucoup** : vérifier dans la source. Une vraie évolution se garde ; une rupture de méthode s'écrit dans la définition.
- **Le droit** : relire les articles R. 123-1 et L. 123-4 du CASF. L'échéance du 31/12/2027 vaut pour le mandat ouvert en mars 2026.
- **Les actions du Département** affichées aux communes (`organisation.json`) : les faire relire par les directions.
