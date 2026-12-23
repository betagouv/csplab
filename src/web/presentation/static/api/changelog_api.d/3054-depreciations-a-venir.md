---
titre: "Changelog : section et filtre pour les dépréciations à venir"
type: ajoute
date: 2026-12-23
pr: 3054
liens:
  - https://github.com/betagouv/csplab/issues/3054
---

La documentation de référence a une section « Dépréciations à venir », qui liste ce qui
sera retiré ou rejeté à une date déjà fixée, avec son échéance.

`GET /api/changelog.md`, `GET /api/changelog.json`, `GET /api/changelog.atom` et la page
du changelog acceptent le filtre `depreciation=a_venir`, qui ne garde que ces
changements. Dans `GET /api/changelog.json`, chaque entrée a un champ `echeance`, `null`
si le changement n'annonce pas de dépréciation.
