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
amends: ADR-012
---

# ADR-013 : Composer l'interface utilisateur avec des vues

## Contexte et problème

Comment compose-t-on l'interface utilisateur de l'ATS pour que chaque partie que le recruteur manipule puisse évoluer et être vérifiée séparément ?

Une page de l'ATS assemble des parties que le recruteur consulte une par une, comme des onglets ou un panneau. Ces parties ont en commun une navigation, des données et parfois un état, comme des filtres.

## Décision

On compose l'interface utilisateur avec des vues : des pages, des onglets et des panneaux. La vue est à la fois l'unité de composition, de routage et de test.

- On compose une vue avec des composants, comme une carte, une modale ou un formulaire. La vue fait ses propres requêtes à l'API et gère ses états de chargement, vide et d'erreur.
- Chaque vue a sa route, et l'imbrication des routes suit celle des layouts. Une vue parente affiche ce que ses vues enfants ont en commun, comme l'en-tête et la navigation. Une vue enfant lit ses identifiants dans l'URL.
- On teste une vue seule, et ses composants à travers elle, comme l'utilisateur s'en sert. Quand des vues enfants partagent un état, comme des filtres, la vue parente le fournit, et on les teste à travers elle.

## Options considérées

1. Une seule vue pour plusieurs onglets, qui choisit l'onglet à afficher d'après la route : elle garde une saisie en cours quand l'utilisateur change d'onglet, mais chaque onglet dépend des données qu'elle lui passe.
2. Une vue par onglet, dans une route enfant. C'est l'option retenue.

## Conséquences

- Le dossier d'un composant signale comment le tester, au sens de l'ADR-012 : on affiche directement une vue de `views/`, et on teste un composant de `components/` par la vue qui l'ouvre, sauf s'il sert à plusieurs vues ou si certains cas sont difficiles à reproduire à l'écran.
- Une vue parente et une vue enfant peuvent demander la même donnée : le cache des requêtes évite le second appel à l'API.

## Confirmation

`router/routes.test.ts` vérifie, en erreur, que chaque composant monté par `routes.ts` est un fichier `views/*View.vue`. Le relecteur d'une PR vérifie le nom des autres composants et les requêtes de chaque vue.
