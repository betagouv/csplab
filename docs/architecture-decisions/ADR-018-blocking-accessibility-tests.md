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

# ADR-018 : Bloquer la fusion sur les tests d'accessibilité de l'ATS

## Contexte et problème

Un échec des tests d'accessibilité de l'ATS doit-il empêcher la fusion d'une PR ?

Un job qui n'est pas requis peut rester en échec sur `main` sans que personne n'agisse, comme le test de l'onglet Historique en décembre 2026 ([PR 2900](https://github.com/betagouv/csplab/pull/2900)).

## Décision

Le job `test-web-a11y` est un contrôle requis pour fusionner dans `main` : une PR dont les tests d'accessibilité de l'ATS échouent ne fusionne pas.

Les tests de navigation au clavier et les tests d'accessibilité des autres pages restent sans effet sur la fusion, comme le prévoit l'ADR-001. Le rapport hebdomadaire, qui applique toutes les règles par défaut d'axe ([guide des tests d'accessibilité](../guides/accessibility_testing.md)), reste aussi sans effet sur la fusion.

## Options considérées

1. Le job est un contrôle requis. C'est l'option retenue.
2. Le job tourne sur chaque PR sans bloquer la fusion, et l'auteur et le relecteur lisent son résultat : une régression entre dans `main` quand personne ne le lit.
3. Seul le rapport hebdomadaire contrôle l'accessibilité : une régression se voit jusqu'à une semaine après sa fusion.

## Conséquences

- Une PR qui ajoute une violation d'accessibilité sur une page testée de l'ATS ne fusionne pas tant que la violation reste.
- Un test d'accessibilité instable bloque aussi les PR, jusqu'à ce qu'on le corrige.
- Une PR qui ne touche pas au web ne lance pas ce job : GitHub compte un job sauté comme réussi.

## Confirmation

La règle de branche « main » du dépôt liste `test-web-a11y` parmi ses contrôles requis.
