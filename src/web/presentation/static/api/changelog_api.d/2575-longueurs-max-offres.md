---
titre: "Offres : une valeur trop longue rejette l'offre, plus tout le lot"
type: corrige
date: 2026-12-01
pr: 2745
liens:
  - https://github.com/betagouv/csplab/issues/2575
---

`POST /api/v1/offres/creer_modifier` : une offre dont l'une de ces valeurs dépasse sa
longueur maximale est désormais rejetée seule, dans `errors`, avec le champ en cause.
Jusqu'ici, la requête entière échouait en `500` et aucune offre du lot n'était
enregistrée.

- `identification.reference` : 100 caractères ;
- `organisation.nom` : 500 caractères ;
- `url_offre` et `url_candidature` : 200 caractères. `url_candidature` doit aussi
  tenir en 200 caractères une fois normalisée, ce qui peut l'allonger : caractères
  accentués encodés, domaine accentué en `xn--…`, `/` ajouté après le domaine quand
  le lien n'a pas de chemin ;
- `email_candidature` : 254 caractères.

Une `url_candidature` acceptée comme URL mais refusée à la normalisation (par exemple
`ftp://…`) était déjà rejetée : l'erreur est désormais rattachée au champ,
`{"url_candidature": ["Saisissez une URL valide."]}`, au lieu d'un texte libre.
