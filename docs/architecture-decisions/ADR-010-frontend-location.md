---
status: proposé
date: 2026-12-10
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
  - Vincent Porte
---

# ADR-010 : Ranger les sources de l'interface utilisateur de l'ATS dans `src/web/frontend`

## Contexte et problème

Où range-t-on les sources de l'interface utilisateur de l'ATS pour que l'arborescence du dépôt montre la nature de chaque dossier ?

La couche `presentation/` de `src/web` contient le code Python qui expose le domaine en HTTP. L'interface utilisateur de l'ATS, écrite en Vue, appelle cette API.

## Décision

On range les sources de l'interface utilisateur de l'ATS dans `src/web/frontend`, à côté des couches Python, et les fichiers construits que Django sert dans `presentation/static/`.

## Options considérées

1. Laisser les sources dans `presentation/` et adapter l'espace de travail de l'éditeur : le chemin range toujours l'interface utilisateur dans une couche Python.
2. `src/web/frontend`. C'est l'option retenue.
3. `src/web/frontend/ats`, un dossier par interface : on ajoute un niveau pour des interfaces qui n'existent pas.

## Conséquences

- On ouvre les sources de l'interface utilisateur dans un espace de travail qui leur est propre.
- Le JavaScript de l'espace candidat, sans étape de build, reste dans `presentation/static/`.

## Confirmation

Le relecteur d'une PR vérifie à la main l'emplacement des sources de l'interface utilisateur.

## Questions ouvertes

- Faut-il ranger l'interface utilisateur de l'ATS hors de `src/web`, avec des paquets partagés entre plusieurs interfaces ? Le déploiement actuel le permet, d'après l'[issue de l'arborescence](https://github.com/betagouv/csplab/issues/2806).
