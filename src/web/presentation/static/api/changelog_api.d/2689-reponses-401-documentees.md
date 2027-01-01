---
titre: "Documentation : les réponses `401` donnent un exemple par refus"
type: corrige
date: 2026-12-01
pr: 2694
liens:
  - https://github.com/betagouv/csplab/issues/2689
---

La documentation Redoc décrit la réponse `401` de chaque route : un exemple par refus
(authentification absente, jeton JWT invalide ou expiré, adresse IP non autorisée) et le
schéma du corps renvoyé. Le comportement de l'API ne change pas.

La réponse `401` de `POST /api/token/refresh` documente aussi le refus d'une adresse IP
non autorisée : `{"detail": "Échec de l'authentification."}`.
