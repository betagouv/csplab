---
titre: "Offres : `vacance_poste` remplace `OUI` et `NON`, et accepte `CREATION`"
type: non_retrocompatible
date: 2026-12-23
pr: 3137
liens:
  - https://github.com/betagouv/csplab/issues/3054
---

`POST /api/v1/offres/creer_modifier`, `GET /api/v1/offres` et
`GET /api/v1/offres/sources/{source_id}` : `vacance_poste` vaut `VACANT` (au lieu de
`OUI`), `SUSCEPTIBLE_VACANT` (au lieu de `NON`) ou `CREATION` (création de poste). Les
offres déjà enregistrées sont converties, sans que leur `date_mise_a_jour` change.

### Compatibilité

À la lecture, `OUI` et `NON` ne sont plus renvoyés. À l'envoi, ils sont dépréciés :
convertis jusqu'au 30 juin 2027, ils feront rejeter l'offre à partir du 1er juillet 2027.
