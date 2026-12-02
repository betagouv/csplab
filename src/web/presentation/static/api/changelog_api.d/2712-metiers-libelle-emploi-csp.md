---
titre: "Métiers : nouveau champ `libelle_emploi_csp`"
type: ajoute
date: 2026-12-02
pr: 2768
liens:
  - https://github.com/betagouv/csplab/issues/2712
---

`GET /api/v1/metiers` : chaque métier renvoyé contient un nouveau champ
`libelle_emploi_csp`, le libellé de l'emploi de référence de son `code_emploi_csp`
(nomenclature INGRES `RMFP_EMPL_REF_CSP`). Ce libellé est commun à tous les métiers
d'un même code : par exemple, les quatre métiers de `ERAGR001` renvoient « Chargée /
Chargé de la sécurité sanitaire de l'alimentation, de la santé des végétaux et du
bien-être animal ». Il vaut `null` si l'emploi de référence n'est pas encore connu.

### Compatibilité

Changement additif : les autres champs d'un métier ne changent pas.
