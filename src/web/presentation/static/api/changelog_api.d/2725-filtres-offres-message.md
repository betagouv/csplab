---
titre: "Offres : un paramètre de lecture invalide renvoie un message lisible"
type: corrige
date: 2026-12-02
pr: 2748
liens:
  - https://github.com/betagouv/csplab/issues/2725
---

`GET /api/v1/offres`, `GET /api/fake-ts/offersummaries` et
`GET /api/fake-ts/offers/getoffer` : l'erreur `400` d'un paramètre invalide renvoyait
dans `error` la représentation Python de l'erreur de validation
(`{'categorie': [ErrorDetail(string='…', code='…')]}`). `error` est désormais un texte
lisible, de la forme `categorie : <motif du refus>`.
