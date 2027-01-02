---
titre: "Offres : `gestion_ats` pour les candidatures gérées dans l'ATS"
type: ajoute
date: 2027-01-02
pr: 3260
liens:
  - https://github.com/betagouv/csplab/issues/3076
---

`POST /api/v1/offres/creer_modifier` accepte `gestion_ats`, un booléen qui vaut `true`
si les candidatures sont gérées dans l'ATS de CSPLab. Dans ce cas, `url_candidature` et
`email_candidature` s'omettent ou valent `null` : une offre qui contient l'un des deux
est rejetée et apparaît dans `errors`.

`GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}` renvoient
`gestion_ats`.

### Compatibilité

Le champ est facultatif : omis ou `null`, il vaut `false`, à la création comme à la mise
à jour, et la règle actuelle ne change pas (soit `url_candidature`, soit
`email_candidature`). En lecture, une offre dont `gestion_ats` vaut `true` n'a ni lien ni
adresse e-mail de candidature.
