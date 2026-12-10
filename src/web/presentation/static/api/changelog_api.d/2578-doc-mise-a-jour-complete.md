---
titre: "Offres : la documentation précise l'identification et la mise à jour complète"
type: corrige
date: 2026-12-09
pr: 2901
liens:
  - https://github.com/betagouv/csplab/issues/2578
---

La documentation de `POST /api/v1/offres/creer_modifier` citait un champ
`identification.source` qui n'existe pas : une offre est identifiée par
`identification.reference` et le `source_id` de l'appel.

Elle précise aussi qu'une mise à jour remplace toute l'offre : un champ facultatif omis
ou envoyé à `null` est effacé, et les lieux envoyés remplacent les lieux enregistrés.
Une offre archivée renvoyée est réactivée. Ces règles décrivent le comportement existant.
