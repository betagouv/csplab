# Organisation du front

Règles de rangement du front Vue, dans `src/web/frontend/src`, que Django livre avec l'API ([ADR-017](../architecture-decisions/ADR-017-ats-single-delivery.md)). Les [conventions de code](frontend_code.md) et les [conventions des tests](frontend_tests.md) complètent ce document.

## Dossiers

```
src/web/frontend/src/
├── app/          # Démarrage, cadre de l'application, navigation, icônes
├── router/       # Arbre des routes, noms des routes, fil d'Ariane
├── views/        # Pages sans logique métier (403, 404)
├── features/     # Un dossier par partie de l'ATS
├── components/   # Kit d'interface : base/ et layout/, un dossier par composant Csp*, et les composants techniques (ErrorBoundary)
├── composables/  # Composables techniques, par catégorie (async, data, dnd, navigation, storage, ui)
├── stores/       # Requêtes et composables lus par plusieurs features
├── api/          # Client HTTP, clés de requête, paramètres de chemin, appels transverses
├── constants/    # Textes des erreurs de l'API
├── utils/        # Fonctions pures sans métier
├── types/        # Types générés depuis le schéma OpenAPI interne (api.d.ts)
├── styles/       # Feuilles globales, tokens, variables, et les modules qui les produisent
├── stories/      # Pages Storybook
└── test/         # Configuration des tests, handlers MSW, fixtures
```

## Features

On range le code du front par feature. Une feature est une partie de l'ATS (`recrutements`, `candidatures`, `tags`), et elle contient :

- `views/` : les vues que le routeur monte ;
- `components/` : ses autres composants, et `components/cells/` les cellules de ses tableaux ;
- `composables/` : ses composables ;
- `constants/` : ses constantes ;
- `utils/` : des fonctions de calcul (`utils/filters.ts`, `utils/kanban.ts`) ;
- à sa racine, `api.ts` pour ses appels à l'API, `queries.ts` pour ses requêtes, `types.ts` pour ses types, et ses fonctions, comme `format.ts`, `columns.ts` ou `siret.ts`.

Règles que la personne qui relit vérifie :

- Le code métier est dans sa feature. Les dossiers racine contiennent du code sans métier, sauf les clés de requête et les paramètres de chemin, dans `api/`, l'utilisateur connecté, l'organisme et les documents d'une candidature, dans `api/` et `stores/`, et les textes des erreurs de l'API, dans `constants/`.
- Le dossier `features/shared/` est exclu. Un code commun à plusieurs features reste dans la feature qui le possède, qui l'expose à l'autre : `candidatures` importe `EtapeRecrutement` de `etapes-recrutement`. Un code commun sans métier va dans un dossier racine.
- Un composable technique, dans `composables/`, ne nomme aucune notion métier. Dès qu'il parle de recrutement, d'étape ou de candidature, il va dans une feature.
- Un nouveau fichier est dans le dossier que ce document lui donne.

Règles qu'ESLint impose (`no-restricted-imports`, hors des tests) :

- `FEATURE_DEPENDENCIES`, dans `src/web/eslint.config.mjs`, déclare les features que chaque feature importe. Une feature absente de cette liste n'importe aucune autre feature, et la configuration refuse un cycle.
- Les dossiers racine n'importent aucune feature ; `app/` et `router/` importent toutes les features. Un import depuis une autre feature passe par l'alias `@/features/`.
- Le kit (`components/`) n'importe ni `api/`, ni `stores/`, ni `app/` : il reçoit les données et les actions par ses props et ses événements.

## Vues et routes

Selon l'[ADR-013](../architecture-decisions/ADR-013-frontend-screen-granularity.md), on compose l'interface utilisateur avec des vues.

- Une vue est un composant que le routeur monte. Elle est dans le dossier `views/` de sa feature, et son nom finit par `View`. Son rôle dépend de sa place dans l'arbre des routes :
  - une page est montée par une route du cadre de l'application, et rend `CspPageHeader` et `CspPageContainer`, selon la décision [« Ossature de page pilotée par la configuration »](../user-interface-decisions/DDR-002-configured-page-frame.md), avec une largeur de la décision [« Largeur de contenu des pages »](../user-interface-decisions/DDR-005-page-content-width.md) ;
  - un onglet est monté par une route enfant dans le `<router-view>` d'une page ou d'un panneau ;
  - un panneau est monté par une route enfant qui ouvre un `CspDrawer` par-dessus la page.
- `router/routes.ts` contient tout l'arbre des routes, et l'imbrication suit l'URL. `router/names.ts` contient les noms des routes, que les vues, les composants et la navigation importent. Une fonction construit un ensemble de routes monté sous plusieurs parents, comme `candidaturePanelRoutes` sous le kanban et sous la liste.
- Un onglet est une route enfant qui monte sa propre vue. Le parent rend `<router-view />`, dans le slot `tab` de `CspPageContainer` pour une page. Les sous-routes d'un onglet (`notes/nouvelle`, `messages/:conversationUuid`) sont des routes enfants de cet onglet. Un onglet dont l'état doit survivre à la visite d'un autre onglet est nommé dans l'`include` d'un `KeepAlive`.
- `app/App.vue` monte le cadre de l'application (`CspAppShell`) une seule fois, autour de `<RouterView>`, et une vue ne l'importe pas.
- Une vue parente fournit l'état que ses vues enfants partagent, comme des filtres, par un [composable](frontend_code.md#composables) de sa feature (`provideCandidaturesFilters`, dans `CandidaturesTabView`).
- Une vue reçoit les paramètres de sa route en props : `props: true`, ou une fonction qui choisit les paramètres qu'elle déclare. Une prop construite par une fonction emploie `satisfies` avec son type.
- Une page ou un panneau donne le titre du document par `useDocumentTitle`, de la partie la plus précise à la plus générale (`Notes - Alice Dupont`).
- Une vue rend une autre vue par `<router-view>`, ou rend une page d'erreur de `views/` (`ForbiddenView`, `NotFoundView`) dans sa zone de contenu.

`router/routes.test.ts` vérifie que chaque route monte un fichier `views/*View.vue`, et vue-tsc les props construites avec `satisfies`. La personne qui relit une PR vérifie les autres règles.

## Données du serveur

On lit les données du serveur par les requêtes de [Pinia Colada](https://pinia-colada.esm.dev/), sans store Pinia (`defineStore`).

- `api.ts` déclare une fonction `async` par endpoint, typée par le schéma OpenAPI (`@/types/api`). Le client `api` gère le CSRF, la redirection vers la connexion et la traduction des erreurs.
- `queries.ts` déclare les requêtes de la feature avec `defineQueryOptions`. Une requête prend sa clé dans `api/queryKeys.ts` et appelle une fonction de `api.ts`.
- `api/queryKeys.ts` est un seul arbre de clés qui suit les chemins de l'API (`organismeKeys`, `recrutementKeys`, `candidatureKeys`). À chaque niveau, `root(params)` est le préfixe du sous-arbre et `detail(params)` la clé du détail : invalider `recrutementKeys.root(params)` invalide toutes les requêtes du recrutement.
- `api/params.ts` déclare les paramètres de chemin. Les clés, les requêtes et les fonctions d'API prennent l'objet des paramètres tel quel.
- Une vue ou un composable lit une requête avec `useQuery`. Un composable de la feature écrit avec `useMutation`, puis invalide les clés qu'il modifie.
- `app/main.ts` règle les valeurs par défaut : une donnée reste fraîche cinq minutes, et une requête ne se relance pas quand la fenêtre reprend le focus.

```ts
// features/tags/queries.ts
export const tagsQuery = defineQueryOptions((params: OrganismeParams) => {
  return {
    key: organismeKeys.tags(params),
    query: () => getTags(params),
  }
})

// features/tags/composables/useTags.ts
export function useTags(organismeUuid: string) {
  const queryCache = useQueryCache()
  const query = useQuery(() => tagsQuery({ organismeUuid }))

  const createMutation = useMutation({
    mutation: (payload: CreateTagPayload) => createTag({ organismeUuid }, payload),
    onSettled: () => queryCache.invalidateQueries({ key: organismeKeys.tags({ organismeUuid }) }),
  })

  return {
    tags: query.data,
    pending: query.isPending,
    error: query.error,
    createTag: createMutation.mutateAsync,
  }
}
```

vue-tsc vérifie les appels avec les types générés, et la tâche `web:lint:types` de la CI échoue quand `types/api.d.ts` diffère du schéma interne. La personne qui relit une PR vérifie les autres règles.
