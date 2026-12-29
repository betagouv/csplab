---
titre: "Documentation : offres actives seulement par source, métiers archivés acceptés"
type: corrige
date: 2026-12-17
pr: 3015
liens:
  - https://github.com/betagouv/csplab/issues/3006
---

Le comportement de l'API ne change pas : la documentation le décrit désormais
correctement.

- `GET /api/v1/offres/sources/{source_id}` : la route renvoie les offres **actives**
  de la source, pas la liste complète. Une offre archivée avec
  `POST /api/v1/offres/archiver` n'est plus renvoyée ; renvoyée à
  `POST /api/v1/offres/creer_modifier`, elle est réactivée. Pour accéder par l'API aux
  offres archivées de vos sources, contactez l'équipe CSPLab.
- `POST /api/v1/offres/creer_modifier` : un métier archivé (`actif` à `false` dans
  `GET /api/v1/metiers`) reste accepté dans `profession.metier`. Ce cas est théorique
  pour l'instant : aucun métier du RMFPv2 n'est archivé.
