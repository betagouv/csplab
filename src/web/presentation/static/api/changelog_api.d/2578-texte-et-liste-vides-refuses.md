---
titre: "Offres : un texte vide ou une liste vide est rejeté"
type: non_retrocompatible
date: 2026-12-17
pr: 2916
liens:
  - https://github.com/betagouv/csplab/issues/2578
  - https://github.com/betagouv/csplab/issues/2942
---

`POST /api/v1/offres/creer_modifier` : une offre est rejetée dans `errors` si un champ
facultatif contient un texte vide (`""`) ou composé seulement d'espaces, ou une liste
vide (`[]`). Le message indique d'omettre le champ ou d'envoyer `null` ; pour un champ à
valeurs imposées (`type_contrat`, `vacance_poste`…), il indique que la valeur n'est pas
un choix valide ; pour une date ou un nombre, que le format n'est pas valide.

### Compatibilité

Une offre qui envoyait `""` ou un texte d'espaces (par exemple dans `description`, `conditions` ou
`localisation[].localisation_label`) ou `[]` (`localisation`, `contacts`,
`contacts[].emails`, listes de `criteres`), jusqu'ici acceptée, est désormais rejetée.
Omettez ces champs ou envoyez `null`.

Les réponses de `GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}`
peuvent encore contenir `""` ou `[]`. Elles seront alignées dans une prochaine version :
`null` remplacera ces valeurs. D'ici là, ne les renvoyez pas telles quelles à
`creer_modifier`.
