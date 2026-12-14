---
status: accepté
date: 2026-12-14
decision-makers:
  - Amaury Leproux
  - Antoine Augusti
  - Lucas Poulain
  - Sofian Thibaut
  - Thomas Grammatico
  - Vincent Porte
amends: ADR-001
---

# ADR-018 : Rendre bloquants les tests d'accessibilité de l'ATS

## Contexte et problème

Comment s'assure-t-on que les pages de l'ATS restent accessibles à chaque recruteur, à mesure que le code évolue ?

L'ATS, comme tout service numérique de l'État, doit respecter le RGAA. Un contrôle automatique vérifie une partie de ses critères à chaque changement, les autres demandent une vérification à la main.

## Décision

Une PR dont les tests d'accessibilité des pages de l'ATS échouent ne fusionne pas. Cette règle amende celle de l'ADR-001 sur les tests non bloquants.

## Options considérées

1. Les tests tournent sur chaque PR sans bloquer la fusion : un échec peut entrer dans `main` et y rester.
2. Les tests tournent seulement dans le rapport hebdomadaire : on découvre une régression après sa fusion.
3. Les tests bloquent la fusion. C'est l'option retenue.

## Conséquences

- Une régression d'accessibilité que les tests détectent sur une page de l'ATS n'entre pas dans `main`.
- Un test d'accessibilité instable bloque les PR qui touchent le web, jusqu'à ce qu'on le corrige.

## Confirmation

Le job `test-web-a11y` fait partie des contrôles requis de la règle de branche de `main`, en erreur.
