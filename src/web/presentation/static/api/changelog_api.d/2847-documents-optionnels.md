---
titre: "Offres : `criteres.documents_optionnels` pour les documents facultatifs"
type: ajoute
date: 2026-12-09
pr: 2891
liens:
  - https://github.com/betagouv/csplab/issues/2847
---

`POST /api/v1/offres/creer_modifier` accepte `criteres.documents_optionnels`, la liste
des documents que le candidat peut joindre sans y être obligé. Ses valeurs sont celles
de `criteres.documents_requis` : `CV`, `LETTRE_MOTIVATION`, `PORTFOLIO`, chacune citée
une fois au plus. Un document ne peut pas être à la fois dans `documents_requis` et
dans `documents_optionnels` : l'offre est alors rejetée et apparaît dans `errors`.

`GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}` renvoient
`criteres.documents_optionnels`, une liste vide si l'offre n'en a pas.

### Compatibilité

Le champ est facultatif : sans lui, `criteres.documents_requis` garde son sens, un
document présent est obligatoire et un document absent n'est pas demandé.
