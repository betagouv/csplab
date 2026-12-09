# Tests du front

Les tests de vue et de composant tournent avec [Vitest](https://vitest.dev/) et [Testing Library](https://testing-library.com/docs/vue-testing-library/intro/), et [Mock Service Worker](https://mswjs.io/docs/) simule l'API. [Stryker](https://stryker-mutator.io/docs/stryker-js/introduction/) mesure ce que ces tests protègent, et [Playwright](https://playwright.dev/python/docs/intro) ouvre l'ATS construit dans un navigateur. Les [conventions des tests du front](../conventions/frontend_tests.md) disent comment les écrire.

## Dans csplab

- `mise run front:test` lance les tests du front, et `mise run front:test -- src/features/recrutements` un seul fichier ou dossier.
- `mise run front:mutation -- recrutements` lance Stryker sur les fichiers TypeScript d'une feature. Il modifie le code par petites étapes et relance les tests : une mutation qui survit montre un comportement qu'aucun test ne protège. La personne qui lit le rapport, `src/web/reports/mutation/index.html`, choisit les mutations qui méritent un test.
- `mise run web:test:e2e -- tests/presentation/ats` lance les tests de bout en bout de l'ATS, écrits en Python. `sign_in(SUPERVISEUR)` ouvre une page connectée avec un compte du jeu de démonstration, que `seed.py` décrit.
- Les tests d'accessibilité ont leur [guide](accessibility_testing.md).

## En cas de blocage

- Un test échoue sur une requête sans handler : ajouter la réponse dans `src/test/handlers/<feature>.ts`, ou la passer au test par `server.use(...)`.
- Un test échoue sur un message de la console : corriger la cause du message, ou l'espionner dans le test qui l'attend.
