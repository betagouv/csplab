---
titre: "Offres : `nombre_postes` pour le nombre de postes à pourvoir"
type: ajoute
date: 2026-12-22
pr: 3135
liens:
  - https://github.com/betagouv/csplab/issues/3053
---

`POST /api/v1/offres/creer_modifier` accepte `nombre_postes`, le nombre de postes à
pourvoir avec l'offre : un nombre entier de 1 à 10. Une valeur hors de ces bornes, ou
`null`, est refusée : l'offre est alors rejetée et apparaît dans `errors`.

`GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}` renvoient
`nombre_postes`.

### Compatibilité

Le champ est facultatif : omis, il vaut 1, à la création comme à la mise à jour. Les
offres déjà enregistrées valent 1.
