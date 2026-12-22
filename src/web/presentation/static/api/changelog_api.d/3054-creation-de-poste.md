---
titre: "Offres : `vacance_poste` accepte `CREATION` et des valeurs plus explicites"
type: ajoute
date: 2026-12-22
pr: 3054
liens:
  - https://github.com/betagouv/csplab/issues/3054
---

`POST /api/v1/offres/creer_modifier` : `vacance_poste` accepte trois nouvelles valeurs :

- `VACANT` : poste vacant, remplace `OUI` ;
- `SUSCEPTIBLE_VACANT` : poste susceptible d'être vacant, remplace `NON` ;
- `CREATION` : création de poste, qui ne pouvait pas s'exprimer jusqu'ici.

### Compatibilité

N'utilisez plus `OUI` ni `NON` : ces valeurs sont dépréciées et seront retirées. D'ici
là, elles restent acceptées et sont converties en `VACANT` et `SUSCEPTIBLE_VACANT`.
