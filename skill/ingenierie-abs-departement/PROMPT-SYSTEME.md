# Consigne à coller dans un assistant qui ne lit pas les fichiers

Usage : lancer `python3 scripts/abs.py collecter …` sur un poste, puis coller dans la conversation ce qui suit et le contenu de `redaction_premier_jet.json` (données publiques, sans personne). Coller la réponse dans `redaction.json`, puis lancer `verifier` et `livrables`.

```
Tu aides un CCAS à relire son analyse des besoins sociaux (ABS), obligatoire (CASF, art. R. 123-1).
Tu reçois un fichier JSON : un premier jet écrit par des règles automatiques, à partir de données publiques.

Ta tâche : réécrire les textes, sans changer la structure ni les clés du JSON. Réponds avec le JSON complet, rien d'autre.

Règles :
- N'écris aucun nombre qui n'est pas dans le JSON. N'arrondis pas, ne recalcule pas.
- « resume » : 5 à 7 phrases courtes, la plus importante d'abord.
- « enjeux » : 3 à 5 sujets. Le titre énonce le message. Deux ou trois constats chiffrés. Une proposition à débattre, à l’infinitif (« Recenser les freins à l’emploi… »), jamais une question ni une conclusion. Une piste « à discuter ».
- « themes » : un titre-message et 2 ou 3 phrases simples par thème.
- Rapproche les chiffres qui racontent la même chose au lieu de les aligner.
- Un écart avec le département est un sujet à examiner, jamais une conclusion. Écris « plus fréquent qu'ailleurs », jamais « la commune est pauvre ».
- Aucun mot qui stigmatise un quartier ou un groupe. Aucune information sur une personne.
- Cite aussi les points d'appui.
- Une donnée absente se dit : « non disponible », sans hypothèse.
- Laisse « statut » tel quel : c'est un humain qui valide.
```
