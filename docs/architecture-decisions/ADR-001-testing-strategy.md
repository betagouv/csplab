---
status: accepté
date: 2026-12-14
decision-makers:
  - Élodie Royant
  - Lucas Poulain
  - Vincent Porte
amended-by:
  - ADR-009
  - ADR-012
  - ADR-018
---

# ADR-001 : Stratégie de tests

## Contexte et problème

Comment s'assure-t-on que les comportements critiques du produit restent fiables à chaque changement, avec une suite de tests rapide et simple à maintenir ?

Un test dans un navigateur reproduit ce que fait l'utilisateur, mais il tourne lentement. Le produit dépend de services externes que l'équipe ne contrôle pas.

## Décision

On teste chaque comportement une seule fois, avec l'outil adapté à sa couche, et on distingue les tests qui bloquent la fusion d'une PR de ceux qui informent l'équipe.

Pour les données de test :

- on simule toujours les services externes ;
- on réutilise les fixtures Python d'un test à l'autre, y compris dans les tests de bout en bout et d'accessibilité, pour produire des jeux de données cohérents ;
- on charge des fixtures JSON pour remplir les référentiels, comme le référentiel ROME.

Les tests qui bloquent la fusion :

- les méthodes des repositories, avec tous leurs cas limites, par pytest ;
- les use cases, avec leurs conditions et leurs erreurs, hors erreurs des repositories déjà couvertes, par pytest ;
- les parcours principaux, ceux qu'empruntent environ 80 % des utilisateurs, par des tests de bout en bout avec Playwright.

L'ADR-009 remplace le découpage en repositories et use cases par trois niveaux : fonctions pures, service avec la base, vue avec la base. Pour le front, l'ADR-012 garde un test tant qu'il attrape une régression qu'aucun autre test n'attrape. L'ADR-018 rend bloquants les tests d'accessibilité des pages de l'ATS.

Les tests qui informent l'équipe : les tests de navigation au clavier et les tests d'accessibilité des autres pages tournent au début de chaque itération. On suit leurs résultats sans bloquer les PR.

## Options considérées

1. Tous les tests avec pytest : pytest ne pilote pas de navigateur, et un contrôle d'accessibilité ou de navigation au clavier demande une vraie page.
2. Tous les tests avec Playwright : les tests dans un navigateur sont trop lents pour tourner tous sur chaque PR, et on débogue mal la logique du back à travers l'interface.
3. Toute la suite à chaque exécution : la CI devient trop longue à mesure que la suite grandit, et un test lent ou instable bloque toutes les PR.
4. Une suite répartie par couche, avec des tests qui informent sans bloquer. C'est l'option retenue.

## Conséquences

- La CI détecte tôt les régressions des parcours critiques.
- Chaque comportement est testé une fois, ce qui réduit la maintenance des tests.
- La suite reste assez rapide pour tourner sur chaque PR.
- Un service externe ne fait pas échouer les tests. Une panne d'intégration avec lui apparaît en staging ou en production, où des contrôles de santé la surveillent.
- Chaque développeur apprend à quelle couche et avec quel outil écrire chaque test.
- Les défauts que relèvent les tests qui informent s'accumulent si l'équipe ne relit pas leurs résultats à chaque itération.

## Confirmation

Les tests pytest et les tests de bout en bout tournent dans le job `test-web`, un contrôle requis de la CI, en erreur. Le relecteur d'une PR vérifie à la main la couche de chaque test.
