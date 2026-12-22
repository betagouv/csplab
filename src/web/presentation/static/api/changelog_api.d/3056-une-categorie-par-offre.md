---
titre: "Offres : une seule catégorie par offre, sauf pour les sources autorisées"
type: non_retrocompatible
date: 2026-12-22
pr: 3136
liens:
  - https://github.com/betagouv/csplab/issues/3056
---

`POST /api/v1/offres/creer_modifier` : une offre dont `categories` contient plusieurs
valeurs différentes est désormais rejetée, sauf si CSPLab a autorisé sa source à en
envoyer plusieurs. Elle apparaît dans `errors`, avec le message « Une seule catégorie est
autorisée par offre pour cette source. ».

Une offre qui répète une même catégorie (`["B", "B"]`) est aussi rejetée, quelle que soit
sa source, avec le message « Une même catégorie ne peut figurer qu'une fois. ». Les
doublons étaient retirés jusqu'ici.

### Compatibilité

Envoyez une seule valeur dans `categories`, sans doublon. Si vos offres doivent en porter plusieurs,
contactez l'équipe CSPLab pour faire autoriser votre source.
