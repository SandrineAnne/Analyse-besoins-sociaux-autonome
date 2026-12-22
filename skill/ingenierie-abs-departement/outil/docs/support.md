# Fiche du support — abs-autonome

Version documentée : 1.3.0

Pour la personne qui répond aux communes.

Règles d'écriture : une réponse par symptôme, tel que l'agent le décrit au téléphone. Une réponse qui ne vaut plus pour la version en service n'est pas effacée : on écrit « jusqu'à x.y » dans « Versions », car des agents gardent parfois une ancienne copie. Chaque message d'erreur codé de l'outil (E-ZONE-NN) a sa réponse. Un défaut corrigé = un test ajouté + une réponse ici.

## L'outil

- Référent : à nommer
- Suppléant : à nommer avant diffusion
- Pour qui : agents et élus de CCAS et CIAS, secrétaires de mairie
- Où est l'outil : un fichier par département, sur le poste de l'utilisateur
- Journaux : aucun
- Données : données publiques dans le fichier ; chiffres de la commune dans son fichier de travail
- Sauvegarde : le fichier de travail, par la commune
- Redémarrer : fermer et rouvrir le fichier
- Revenir à la version précédente : rouvrir l'ancien fichier

## Réponses

### L'outil affiche une page blanche
- Versions : toutes
- Mots-clés : écran blanc, rien ne s’affiche
- Messages : aucun
- Causes probables : navigateur ancien ; aperçu de la messagerie ; téléchargement coupé
- Vérifier : ouvrir avec Edge ou Firefox récent ; comparer la taille du fichier
- Faire : enregistrer le fichier sur le poste, puis l’ouvrir ; sinon le télécharger à nouveau
- Réponse à donner à l'agent : enregistrez le fichier sur votre poste avant de l’ouvrir
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### L'agent ne retrouve pas son travail
- Versions : toutes
- Mots-clés : travail perdu, plus rien, disparu
- Messages : aucun
- Causes probables : fenêtre fermée sans enregistrer
- Vérifier : chercher « Mon ABS » dans les téléchargements
- Faire : bouton « Reprendre un travail »
- Réponse à donner à l'agent : le travail est dans le fichier « Mon ABS … - travail.json » ; sans ce fichier, il faut ressaisir
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Les chiffres semblent faux
- Versions : toutes
- Mots-clés : calcul faux, résultat bizarre
- Messages : aucun
- Causes probables : année différente ; petit effectif ; découpage communal récent
- Vérifier : année et définition de l’indicateur (fichier Excel), puis la source
- Faire : comparer avec la source citée
- Réponse à donner à l'agent : chaque source a son année et sa méthode ; ne diffusez pas ce chiffre avant la réponse
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### L'outil est lent ou ne répond plus
- Versions : toutes
- Mots-clés : lent, bloqué, figé
- Messages : aucun
- Causes probables : poste ancien ; tous les documents en une fois
- Vérifier : mémoire du poste, onglets ouverts
- Faire : télécharger les documents un par un
- Réponse à donner à l'agent : la préparation du rapport peut prendre jusqu’à une minute sur un poste ancien
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### L'agent n'a pas accès à l'outil
- Versions : toutes
- Mots-clés : lien cassé, téléchargement bloqué
- Messages : aucun
- Causes probables : messagerie qui bloque les fichiers .html
- Vérifier : essayer un autre moyen de transmission
- Faire : déposer le fichier sur un partage
- Réponse à donner à l'agent : demandez le fichier par un partage plutôt que par courriel
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce fichier contient des informations sur des personnes (E-IMPORT-01)
- Versions : toutes
- Mots-clés : E-IMPORT-01, ce fichier contient des informations sur des personnes
- Messages : E-IMPORT-01
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : remplacer la liste par des totaux ; ne jamais demander le fichier à l’agent
- Réponse à donner à l'agent : Il n’a pas été lu et rien n’en est gardé. L’outil n’accepte que des totaux, par exemple « 42 aides en 2026 ».
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce fichier n’est pas un tableur lisible (E-IMPORT-02)
- Versions : toutes
- Mots-clés : E-IMPORT-02, ce fichier n’est pas un tableur lisible
- Messages : E-IMPORT-02
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : l’enregistrer au format .xlsx ou .csv
- Réponse à donner à l'agent : Enregistrez-le au format .xlsx ou .csv, puis recommencez.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce fichier est trop volumineux (E-IMPORT-03)
- Versions : toutes
- Mots-clés : E-IMPORT-03, ce fichier est trop volumineux
- Messages : E-IMPORT-03
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : garder seulement les totaux
- Réponse à donner à l'agent : La limite est de 15 Mo. Un tableau de totaux pèse beaucoup moins : vérifiez qu’il ne s’agit pas d’une liste de dossiers.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce fichier est protégé ou dans un ancien format (E-IMPORT-04)
- Versions : toutes
- Mots-clés : E-IMPORT-04, ce fichier est protégé ou dans un ancien format
- Messages : E-IMPORT-04
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : retirer le mot de passe et enregistrer en .xlsx
- Réponse à donner à l'agent : Ouvrez-le dans Excel, retirez le mot de passe, puis enregistrez-le au format .xlsx.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Aucun tableau reconnu dans ce fichier (E-IMPORT-05)
- Versions : toutes
- Mots-clés : E-IMPORT-05, aucun tableau reconnu dans ce fichier
- Messages : E-IMPORT-05
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : partir du tableur modèle
- Réponse à donner à l'agent : Utilisez le tableur modèle, ou une première ligne avec « Rubrique » et des années (2024, 2025, 2026).
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce fichier ne vient pas d’ABS autonome (E-REPRISE-01)
- Versions : toutes
- Mots-clés : E-REPRISE-01, ce fichier ne vient pas d’abs autonome
- Messages : E-REPRISE-01
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : choisir le fichier « Mon ABS … - travail.json »
- Réponse à donner à l'agent : Choisissez un fichier dont le nom commence par « Mon ABS ».
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce travail a été fait avec une version plus récente (E-REPRISE-02)
- Versions : toutes
- Mots-clés : E-REPRISE-02, ce travail a été fait avec une version plus récente
- Messages : E-REPRISE-02
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : télécharger la dernière version de l’outil
- Réponse à donner à l'agent : Téléchargez la dernière version de l’outil, puis recommencez.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce travail concerne un autre département (E-REPRISE-03)
- Versions : toutes
- Mots-clés : E-REPRISE-03, ce travail concerne un autre département
- Messages : E-REPRISE-03
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : ouvrir le fichier du bon département
- Réponse à donner à l'agent : Ouvrez l’outil de ce département pour le reprendre.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### La commune de ce travail n’existe plus dans les données (E-REPRISE-04)
- Versions : toutes
- Mots-clés : E-REPRISE-04, la commune de ce travail n’existe plus dans les données
- Messages : E-REPRISE-04
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : choisir la nouvelle commune et ressaisir
- Réponse à donner à l'agent : Elle a peut-être fusionné : choisissez la nouvelle commune et importez à nouveau vos chiffres.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Le navigateur n’a pas pu créer une image (E-IMAGE-01)
- Versions : toutes
- Mots-clés : E-IMAGE-01, le navigateur n’a pas pu créer une image
- Messages : E-IMAGE-01
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : fermer des onglets et recommencer
- Réponse à donner à l'agent : Fermez les autres onglets, puis recommencez.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce logo ne peut pas être utilisé (E-LOGO-01)
- Versions : toutes
- Mots-clés : E-LOGO-01, ce logo ne peut pas être utilisé
- Messages : E-LOGO-01
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : convertir l’image en PNG ou JPG
- Réponse à donner à l'agent : Choisissez une image PNG ou JPG de moins de 2 Mo.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact

### Ce texte semble désigner une personne (E-TEXTE-01)
- Versions : toutes
- Mots-clés : E-TEXTE-01, ce texte semble désigner une personne
- Messages : E-TEXTE-01
- Causes probables : voir le message
- Vérifier : le format et le contenu du fichier, sans se le faire envoyer s’il est nominatif
- Faire : réécrire sans nom ni numéro
- Réponse à donner à l'agent : Décrivez la situation sans nom, ni numéro, ni date de naissance.
- Transmettre à : référent des données, avec le nom du département, la version (bas de page) et le message exact
