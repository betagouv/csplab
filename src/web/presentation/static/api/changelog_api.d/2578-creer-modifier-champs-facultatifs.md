---
titre: "Offres : un champ facultatif sans valeur s'omet ou vaut `null`"
type: modifie
date: 2026-12-09
pr: 2901
liens:
  - https://github.com/betagouv/csplab/issues/2578
---

`POST /api/v1/offres/creer_modifier` : une seule règle pour « pas de valeur ». Les
champs facultatifs du guide s'omettent ou valent `null`, au choix : les deux formes
sont désormais acceptées partout. Deviennent facultatifs `url_offre`,
`description.mission`, `description.profil`, `description.employeur`,
`description.complements`, `localisation[].localisation_label`,
`contacts[].emails` et les blocs `localisation`, `criteres`, `conditions` et
`contacts`. Les champs déjà facultatifs (`criteres.diplome_niveau`,
`conditions.management`…) acceptent désormais `null`. `organisation.siret` reste
obligatoire.

Le texte vide (`""`) et la liste vide (`[]`) seront refusés dans une prochaine
version : remplacez-les dès maintenant par une clé omise ou par `null`.
