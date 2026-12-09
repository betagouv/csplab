---
status: proposé
date: 2026-12-09
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
---

# ADR-019 : Lire les données du serveur avec Pinia Colada

## Contexte et problème

Comment le front lit-il et modifie-t-il les données du serveur, pour qu'une vue affiche des données à jour sans recharger ce qu'une autre vue a déjà chargé ?

Plusieurs vues de l'ATS affichent les mêmes données, comme les candidatures d'un recrutement dans le kanban et dans la liste.

## Décision

On lit et on modifie les données du serveur par les requêtes et les mutations de [Pinia Colada](https://pinia-colada.esm.dev/). Une mutation invalide les données qu'elle change. On ne déclare pas de store Pinia pour les données du serveur.

## Conséquences

- Une donnée qu'une vue a chargée sert aux autres vues qui la lisent, sans nouvel appel au serveur, tant qu'elle est fraîche.
- Après une modification, les vues qui lisent la donnée changée l'affichent à jour.
- L'équipe déclare une requête pour chaque donnée du serveur, et une invalidation pour chaque modification.

## Confirmation

Le relecteur d'une PR vérifie à la main qu'une donnée du serveur passe par une requête, et qu'une mutation invalide les données qu'elle change, d'après l'[organisation du front](../conventions/frontend_organisation.md).

## Questions ouvertes

- L'équipe tient-elle Pinia Colada pour un choix ferme ou à l'essai, et qu'est-ce qui l'amènerait à le réviser ?
