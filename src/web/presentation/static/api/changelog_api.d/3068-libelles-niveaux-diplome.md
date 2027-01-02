---
titre: "Offres : la documentation décrit les 8 valeurs de `diplome_niveau`"
type: corrige
date: 2027-01-02
pr: 3256
liens:
  - https://github.com/betagouv/csplab/issues/3068
---

`POST /api/v1/offres/creer_modifier` : la documentation de `criteres.diplome_niveau`
donne le libellé de chaque niveau, de `1` (maîtrise des savoirs de base) à `8`
(doctorat), selon la nomenclature nationale des niveaux de diplôme
([article D6113-19 du Code du travail](https://code.travail.gouv.fr/code-du-travail/d6113-19)).
Le guide cite des exemples de diplômes.

### Compatibilité

Les valeurs acceptées ne changent pas. Vérifiez votre correspondance : « sans
diplôme » s'envoie au niveau `2`, un CAP ou un BEP au niveau `3`, un baccalauréat au
niveau `4`, un bac +4 au niveau `6`.
