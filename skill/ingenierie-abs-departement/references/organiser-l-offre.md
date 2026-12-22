# Organiser l'offre d'ingénierie

## Qui fait quoi
| Rôle | Tâches |
|---|---|
| Responsable de l'offre | choisit la voie, demande les avis, prévient les communes, répond aux questions |
| Référent des données (et un suppléant) | mise à jour annuelle, contrôle, publication |
| Directions des solidarités | valident les actions et partenaires de `organisation.json`, disent quelles données agrégées elles peuvent fournir |
| Commune, CCAS ou CIAS | relit, complète, mène la concertation, présente et décide |

## Par où commencer
1. Remplir `organisation.json` et le faire relire par les directions.
2. Choisir trois communes volontaires : petite, moyenne, grande.
3. Leur donner l'outil sans formation. Noter où elles s'arrêtent et le temps passé.
4. Corriger, puis ouvrir à toutes les communes tenues à un CCAS : `abs.py liste --dep <numéro>`.
5. Décider sur des faits : synthèse produite sans aide ? analyse présentée ? étude évitée ?

## Deux postures, à annoncer clairement
- **À s'approprier** : vous remettez l'outil ou le kit, la commune fait le reste.
- **Accompagnée** : vous aidez aussi à relire et à animer. Dire combien de communes par an vous pouvez suivre.

## Ce qu'il faut dire aux communes
- Les données publiques ne disent pas tout : la concertation est obligatoire.
- L'outil ne remplace ni un observatoire local, ni une étude approfondie quand elle est nécessaire. S'il en existe déjà un, commencer par lui.
- Leurs chiffres restent chez elles. Vous ne les recevez pas.
- Petite commune : beaucoup de « n.d. ». C'est la protection des personnes. L'intercommunalité donne alors une meilleure base.

## Données que le département peut ajouter
APA, PCH, FSL, RSA accompagné, PMI : seulement en totaux, jamais en dessous de 5 personnes (ou le seuil fixé par votre DPO), après accord de la direction concernée. Les annoncer dans `donnees_a_fournir`.
