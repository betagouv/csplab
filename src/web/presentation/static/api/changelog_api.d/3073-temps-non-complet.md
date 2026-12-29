---
titre: "Offres : `TEMPS_PARTIEL` est documenté comme un temps non complet"
type: modifie
date: 2026-12-21
pr: 3099
liens:
  - https://github.com/betagouv/csplab/issues/3073
---

`POST /api/v1/offres/creer_modifier` : `conditions.temps_travail` décrit la quotité du
poste. `TEMPS_PARTIEL` y désigne un poste à temps non complet (moins de 35 heures par
semaine), et non le temps partiel qu'un agent peut demander sur un poste à temps
complet. Le schéma et le guide utilisent désormais ce vocabulaire statutaire.

`GET /api/fake-ts/offers/getoffer` : le `label` de `customFields.description.customCodeTable3`
pour `TEMPS_PARTIEL` devient « Temps non complet » (au lieu de « Temps incomplet »).

### Compatibilité

Ce changement est rétrocompatible : les valeurs `NON_DEFINI`, `TEMPS_PLEIN` et
`TEMPS_PARTIEL` ne changent pas.
