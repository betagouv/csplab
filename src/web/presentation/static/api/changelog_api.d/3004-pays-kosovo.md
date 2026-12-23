---
titre: "Offres et organismes : le Kosovo est accepté avec le code `XKX`"
type: ajoute
date: 2026-12-17
pr: 3009
liens:
  - https://github.com/betagouv/csplab/issues/3004
---

Le Kosovo n'a pas de code dans la norme ISO 3166-1. Il prend désormais le code
provisoire `XKX`, utilisé par la Commission européenne, seule exception au référentiel
ISO :

- `POST /api/v1/offres/creer_modifier` et `POST /api/v1/organismes/creer_modifier` :
  `localisation[].pays` accepte `XKX`, avec `region` et `departement` à `null` comme
  pour tout pays étranger. Le code reste attendu en majuscules : `xkx` est rejeté ;
- `GET /api/v1/offres` : le filtre `pays` accepte `XKX` ;
- `GET /api/fake-ts/offersummaries` : le filtre `country` accepte `XKX`, et l'objet
  codé `country` d'une offre au Kosovo a le libellé « Kosovo » ;
- `GET /api/fake-ts/referentials/country` : liste `XKX` (« Kosovo »), dans la zone
  `EUROPE`.

### Compatibilité

Ce changement est rétrocompatible : les codes acceptés jusqu'ici le restent.
