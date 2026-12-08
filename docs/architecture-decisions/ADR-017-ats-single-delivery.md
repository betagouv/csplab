---
status: accepté
date: 2026-12-08
decision-makers:
  - Amaury Leproux
  - Antoine Augusti
  - Lucas Poulain
  - Sofian Thibaut
  - Thomas Grammatico
  - Vincent Porte
supersedes: ADR-010
---

# ADR-017 : Livrer l'interface utilisateur et l'API de l'ATS ensemble

## Contexte et problème

Comment livre-t-on l'ATS pour que les recruteurs utilisent un outil cohérent, et que l'équipe garde une exploitation simple ?

## Décision

On livre l'interface utilisateur et l'API de l'ATS ensemble, dans une seule application, servie par Django.

On revoit cette décision si l'équipe a besoin de livrer ou de dimensionner l'une sans l'autre.

## Options considérées

1. Django sert le front, sous forme de fichiers statiques. C'est l'option retenue.
2. Django sert la page, et un CDN les scripts et les styles : Django est moins sollicité, mais l'équipe ajoute un service à faire homologuer.
3. On déploie une application à part pour le front, placée devant Django : le front peut être déployé indépendamment, avec une exigence supplémentaire de vérification de compatibilité d'API.

## Conséquences

- Le recruteur a toujours une interface et une API de la même version, et une seule connexion.
- L'équipe a un seul déploiement à suivre.
- Chaque correction, même petite, passe par la livraison de toute l'application.
- Une panne de Django arrête tout l'ATS.

## Confirmation

Dans la CI, les tests de bout en bout ouvrent l'ATS comme il est livré : l'interface construite, servie par Django.
