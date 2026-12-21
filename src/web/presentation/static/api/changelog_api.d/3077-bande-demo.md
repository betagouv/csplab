---
titre: "Offres : la bande démo s'ajoute aux documents de candidature"
type: ajoute
date: 2026-12-21
pr: 3100
liens:
  - https://github.com/betagouv/csplab/issues/3077
---

`POST /api/v1/offres/creer_modifier` : `criteres.documents_requis` et
`criteres.documents_optionnels` acceptent `BANDE_DEMO` (bande démo), en plus de `CV`,
`LETTRE_MOTIVATION` et `PORTFOLIO`, avec les mêmes règles de doublon.

`GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}` peuvent renvoyer
`BANDE_DEMO` dans ces deux listes.

`GET /api/fake-ts/offers/getoffer` : le référentiel Talentsoft « Documents à
transmettre » ne connaît pas la bande démo. Une liste `documents_requis` qui la
contient donne `customFields.applicantCriteria.customCodeTable1` à `null`, comme toute
combinaison sans équivalent Talentsoft.

### Compatibilité

Ce changement est rétrocompatible pour l'envoi. En lecture, les deux listes peuvent
contenir une valeur de plus.
