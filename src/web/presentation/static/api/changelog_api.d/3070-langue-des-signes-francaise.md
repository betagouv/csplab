---
titre: "Offres : la langue des signes française est acceptée avec le code `FSL`"
type: ajoute
date: 2026-12-21
pr: 3098
liens:
  - https://github.com/betagouv/csplab/issues/3070
---

La langue des signes française n'a pas de code dans la norme ISO 639-1. Elle prend
désormais son code ISO 639-3 `FSL`, seule exception au référentiel ISO 639-1 :

- `POST /api/v1/offres/creer_modifier` : `criteres.langues[].iso_code` accepte `FSL`
  (`fsl` est enregistré en majuscules), avec un niveau de `A1` à `C2` comme pour toute
  langue. Aucun autre code sur 3 lettres n'est accepté ;
- `GET /api/v1/offres` et `GET /api/v1/offres/sources/{source_id}` peuvent renvoyer
  `FSL` dans `criteres.langues[].iso_code`.

### Compatibilité

Ce changement est rétrocompatible pour l'envoi : les codes acceptés jusqu'ici le
restent. En lecture, `iso_code` peut désormais compter 3 caractères.
