---
titre: "Offres : une référence en double dans un envoi ne fait plus échouer tout l'envoi"
type: corrige
date: 2026-12-18
pr: 3036
liens:
  - https://github.com/betagouv/csplab/issues/3005
---

`POST /api/v1/offres/creer_modifier` : quand plusieurs offres d'un même envoi portent
la même `identification.reference`, elles sont toutes rejetées dans `errors`, chacune
avec son `index`, y compris celles qui sont valides. Les autres offres de l'envoi sont
créées ou mises à jour. Jusqu'ici, deux nouvelles offres de même référence faisaient
échouer tout l'envoi en `500`, sans rien enregistrer, et deux offres existantes de même
référence étaient toutes deux appliquées, la dernière l'emportant.

### Compatibilité

Envoyez chaque référence une seule fois par appel. `"auto"` peut toujours figurer
plusieurs fois : chaque offre reçoit sa propre référence.
