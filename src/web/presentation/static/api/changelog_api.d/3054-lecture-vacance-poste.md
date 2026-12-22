---
titre: "Lecture des offres : `vacance_poste` ne renvoie plus `OUI` ni `NON`"
type: non_retrocompatible
date: 2026-12-22
pr: 3054
liens:
  - https://github.com/betagouv/csplab/issues/3054
---

`GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}` : `vacance_poste` vaut
`VACANT` au lieu de `OUI`, `SUSCEPTIBLE_VACANT` au lieu de `NON`, et `CREATION` pour une
création de poste. Les offres déjà enregistrées sont converties, sans que leur
`date_mise_a_jour` change.

`GET /api/fake-ts/offersummaries` et `GET /api/fake-ts/offers/getoffer` :
`professionalCategory` ne change pas pour les offres existantes, et vaut `null` pour une
création de poste, sans équivalent Talentsoft.

### Compatibilité

Si vous lisez `vacance_poste`, remplacez `OUI` par `VACANT` et `NON` par
`SUSCEPTIBLE_VACANT`, et prévoyez la valeur `CREATION`.
