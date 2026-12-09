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

Plusieurs vues affichent les mêmes données, comme un recrutement dans sa page, dans ses onglets et dans le panneau d'une candidature.

## Décision

On lit les données du serveur par des requêtes [Pinia Colada](https://pinia-colada.esm.dev/), déclarées par chaque feature. Leurs clés sont rangées dans un seul arbre, qui suit les chemins de l'API. Une modification passe par une mutation, qui invalide les clés des données qu'elle change. On ne déclare pas de store Pinia pour les données du serveur.

On revoit cette décision si le front a besoin de données hors ligne, ou de données que le serveur pousse en temps réel.

## Options considérées

1. Des stores Pinia, un par entité : on maîtrise chaque chargement, mais on écrit soi-même le cache, la mise en commun des requêtes identiques et l'invalidation.
2. Un appel à l'API dans chaque vue, sans cache : le code est simple, mais deux vues qui affichent la même donnée la chargent deux fois, et peuvent afficher deux versions différentes.
3. Des requêtes Pinia Colada, avec un arbre de clés. C'est l'option retenue.

## Conséquences

- Une donnée chargée une fois sert toutes les vues qui la lisent, et reste fraîche cinq minutes (`app/main.ts`).
- Invalider la racine d'un recrutement recharge toutes les requêtes de ce recrutement.
- Les erreurs des requêtes remontent à Sentry par le plugin de Pinia Colada.
- Une personne qui arrive doit apprendre les requêtes, les mutations et les clés de Pinia Colada.

## Confirmation

La personne qui relit une PR vérifie qu'une donnée du serveur passe par une requête de `queries.ts`, avec une clé de `api/queryKeys.ts`, et qu'une mutation invalide les clés qu'elle change, d'après l'[organisation du front](../conventions/frontend_organisation.md).
