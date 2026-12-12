# Conventions des tests du front

Règles d'écriture des tests du front. L'[ADR-012](../architecture-decisions/ADR-012-frontend-testing-strategy.md) dit quoi tester et à quel niveau, et le [guide des tests du front](../guides/frontend_testing.md) dit comment les lancer.

## Tests de vue et de composant

- Un élément se trouve par son rôle et son nom accessible (`findByRole`, `getByRole`), comme le fait un lecteur d'écran.
- Les interactions passent par `setupUser()`, de `src/test/render.ts`.
- Un test vérifie ce qui est affiché, la route et les arguments de l'appel à l'API. Son titre nomme un comportement : `it('shows an error when the recrutements fail to load')`.
- Un test vérifie une notification en montant le composant par `withToaster(component, props)`, de `src/test/render.ts`, puis en trouvant son titre avec `findByRole('heading', { name })`.
- Un test qui attend un message dans la console l'espionne avec `vi.spyOn(console, 'error').mockImplementation(() => {})` et vérifie l'appel.
- Un test d'un formulaire ouvert dans un tiroir rouvre le tiroir et vérifie que le formulaire est vide.
- Un test d'une boîte de dialogue de confirmation vérifie sa phrase avec `toHaveAccessibleDescription`.
- Les données que lisent plusieurs fichiers de test sont dans `src/test/fixtures/`, typées par les types de l'API.
- `features/recrutements/views/RecrutementView.test.ts` est le modèle d'un test de page, et `components/base/CspSearchBar/CspSearchBar.test.ts` celui d'un test de composant.

`src/test/setup.ts` prépare chaque test :

- il simule le compte connecté (`getMe`) avec un compte qui n'appartient à aucun organisme ; un test qui a besoin d'un organisme, d'un rôle ou d'un échec de chargement donne sa propre valeur à `vi.mocked(getMe)` ;
- il fait échouer un test qui écrit par `console.warn` ou `console.error` ;
- il ferme les notifications après chaque test.

[Vitest](https://vitest.dev/config/mockreset) réinitialise chaque mock avant chaque test (`mockReset` dans `vite.config.ts`) : un mock retrouve l'implémentation donnée à `vi.fn()`.

## Réponses de l'API

Les tests répondent aux appels à l'API avec [Mock Service Worker](https://mswjs.io/docs/).

- `src/test/handlers/<feature>.ts` contient les handlers par défaut d'une feature et les fonctions qui construisent ses autres réponses. `src/test/server.ts` les charge tous.
- Un test qui a besoin d'une autre réponse passe une de ces fonctions à `server.use(...)`. `src/test/setup.ts` remet les handlers à zéro après chaque test.
- Une requête sans handler fait échouer le test.
- Une nouvelle feature qui appelle l'API a son fichier dans `src/test/handlers/`, ajouté à `src/test/server.ts`. `getMe` est le seul appel à l'API simulé comme une fonction.

## Tests de bout en bout

Les tests de `src/web/tests/presentation/ats/e2e/` suivent les parcours critiques de l'ATS avec Playwright, sur le vrai back et le jeu de démonstration.

- Après une modification, un test recharge la page et vérifie que la modification est toujours là.
- Un élément que plusieurs parcours emploient se trouve par `e2e/locators.py`.

## Contrôles

ESLint applique aux tests les règles Vue d'[`eslint-plugin-testing-library`](https://github.com/testing-library/eslint-plugin-testing-library), et refuse un test sauté, un test sans assertion, un `expect` dans une condition, hors d'un test ou sans matcher, et un `vi.mock` du module `api` d'une feature (`csplab/no-api-module-mock`). La personne qui relit une PR vérifie les autres règles.
