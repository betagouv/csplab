---
titre: "Lecture des offres : `metier_libelle` est le libellé de l'emploi de référence"
type: modifie
date: 2026-12-04
pr: 2769
liens:
  - https://github.com/betagouv/csplab/issues/2712
---

`GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}` : `profession.metier_libelle` renvoie
désormais le libellé de l'emploi de référence du code `profession.metier`
(nomenclature INGRES `RMFP_EMPL_REF_CSP`), le même que `libelle_emploi_csp` dans
`GET /api/v1/metiers`. Il renvoyait jusqu'ici le libellé du premier métier de ce code,
alors qu'un code regroupe souvent plusieurs métiers aux libellés différents.

Par exemple, une offre au code `ERAGR001` renvoie « Chargée / Chargé de la sécurité
sanitaire de l'alimentation, de la santé des végétaux et du bien-être animal », au
lieu de « Personne ressource en santé et protection animales ».

### Compatibilité

Le champ ne change ni de nom ni de type : seule sa valeur change, pour environ un
tiers des offres. Il vaut toujours `null` si le code est inconnu.
