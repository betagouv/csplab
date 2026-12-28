---
titre: "Offres : `vacance_poste` rejettera `OUI` et `NON` à partir du 1er juillet 2027"
type: modifie
date: 2026-12-23
pr: 3138
echeance: 2027-07-01
liens:
  - https://github.com/betagouv/csplab/issues/3054
---

`POST /api/v1/offres/creer_modifier` : les valeurs dépréciées `OUI` et `NON` de
`vacance_poste` sont acceptées jusqu'au 30 juin 2027 inclus (heure de Paris). À partir
du 1er juillet 2027, une offre qui les utilise sera rejetée dans `errors`.

### Compatibilité

Remplacez `OUI` par `VACANT` et `NON` par `SUSCEPTIBLE_VACANT` avant cette date.
