---
titre: "Offres : un élément `null` dans une liste ne rejette que son offre"
type: corrige
date: 2026-12-10
pr: 2901
liens:
  - https://github.com/betagouv/csplab/issues/2578
---

- `POST /api/v1/offres/creer_modifier` : un élément `null` dans `localisation` ou
  `contacts` (par exemple `"localisation": [null]`) ne fait plus échouer toute la
  requête avec une erreur 500. Seule l'offre concernée est rejetée, dans `errors`, et
  les autres offres du lot sont enregistrées.
