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
amends: ADR-001
amended-by: ADR-013
---

# ADR-012 : Stratégie de tests du front

## Contexte et problème

Comment s'assure-t-on que l'interface utilisateur de l'ATS se comporte comme le recruteur l'attend, à mesure que le code du front et l'API évoluent ?

On peut vérifier les comportements attendus d'une interface utilisateur à plusieurs niveaux, qui se recouvrent parfois : la logique d'une fonction ou d'un composable, le rendu ou la réactivité d'un composant seul, de plusieurs composants assemblés dans une vue, un parcours complet dans le navigateur.

Un relevé des tests à reprendre est documenté dans [une epic](https://github.com/betagouv/csplab/issues/2490).

## Décision

On teste d'abord ce que l'utilisateur voit et fait à l'écran. Selon le comportement à vérifier, un test monte l'application avec ses routes, une vue ou un seul composant. On teste différents niveaux :

- une fonction pure, par des tests unitaires ;
- un composable, par un test de sa logique, seulement quand certains cas sont difficiles à reproduire à l'écran ;
- un composant de `components/base`, par un test de son contrat ;
- un comportement qui change l'URL ou en dépend (changer d'onglet, ouvrir un panneau, lire un paramètre, suivre une redirection), par un test qui ouvre l'application à une URL et passe par ses vraies routes ;
- une vue, comme une page ou un onglet, montée directement quand le comportement testé reste dans cette vue ;
- un dialogue, un formulaire de tiroir ou une carte, par la vue qui les ouvre, sauf s'ils servent à plusieurs vues ou si certains cas sont difficiles à reproduire à l'écran ;
- un parcours critique, par un test de bout en bout avec Playwright ;
- l'accessibilité d'une page ou d'un dialogue, par un contrôle automatique avec axe, lancé dans le navigateur.

On garde un test tant qu'il attrape une régression qu'aucun autre test n'attrape. Cette règle amende, pour le front, celle de l'ADR-001 qui teste un comportement une seule fois.

Les tests simulent le serveur avec Mock Service Worker, dont les réponses sont typées par le schéma de l'API.

Les conventions d'écriture des tests restent dans [`frontend_conventions.md`](../conventions/frontend_conventions.md).

## Options considérées

Pour le niveau de test entre le composant et la page :

1. Un test par composant et par composable : chaque déplacement de logique réécrit des tests sans changement à l'écran.
2. La page comme niveau par défaut : elle ne recouvre pas forcément une unité cohérente pour l'utilisateur.
3. Choisir ce que le test monte selon ce qu'il vérifie. C'est l'option retenue.

Pour la frontière avec le serveur :

1. `vi.mock` sur les modules d'api : le client HTTP n'est jamais testé.
2. Des tests de contrat entre le front et le back (Pact) : les types générés depuis le schéma OpenAPI suffisent pour l'instant.
3. Mock Service Worker, qui simule le serveur et laisse tourner le vrai code d'appel. C'est l'option retenue.

## Conséquences

- Un refactoring à l'intérieur d'une vue laisse ses tests verts.
- Les tests exécutent le client HTTP, et une évolution de contrat d'API provoque l'échec de la vérification des types des réponses simulées.

## Confirmation

- ESLint refuse, en erreur, un `vi.mock` du module `api` d'une feature qui a un fichier dans `src/test/handlers/` (règle `csplab/no-api-module-mock`).
- Une requête sans réponse simulée fait échouer le test.
- Le relecteur d'une PR vérifie le niveau de chaque test et sa pertinence.
