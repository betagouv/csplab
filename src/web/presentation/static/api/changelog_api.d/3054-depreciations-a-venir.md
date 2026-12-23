---
titre: "Changelog : section et filtre pour les dépréciations à venir"
type: ajoute
date: 2026-12-23
pr: 3140
liens:
  - https://github.com/betagouv/csplab/issues/3054
---

La documentation de référence liste les dépréciations à venir. Le filtre
`depreciation=a_venir` de `GET /api/changelog.md`, `GET /api/changelog.json`,
`GET /api/changelog.atom` et de la page du changelog ne garde qu'elles. Le JSON a un
nouveau champ `echeance`, `null` hors dépréciation.
