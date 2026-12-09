# Conventions du front

Règles d'écriture du front Vue. Le [guide de mise](../guides/mise.md) donne les commandes qui lancent et contrôlent le front.

## Organisation du projet

Le projet est l'ATS : ses features sont à la racine de `features/`. Le code métier est réparti en features, et le code réutilisable sans métier est dans les dossiers racine. L'[ADR-010](../architecture-decisions/ADR-010-frontend-location.md) place le front dans `src/web/frontend`.

```
src/web/frontend/src/
├── app/                    # Démarrage et configuration de l'application (main.ts, App.vue, navigation.ts, icônes)
├── router/                 # Arbre des routes (routes.ts), noms de routes partagés (names.ts), éléments de fil d'Ariane partagés (breadcrumb.ts)
├── views/                  # Pages de l'application sans logique métier (NotFound, Forbidden)
│
├── features/               # Modules métier autonomes : vues et composants métier
│   ├── recrutements/
│   │   ├── views/          # Vues montées par le routeur (*View.vue)
│   │   ├── components/     # Composants propres à la feature
│   │   ├── composables/    # Composables propres à la feature
│   │   ├── constants/      # Constantes propres à la feature
│   │   ├── utils/          # Fonctions utilitaires propres à la feature
│   │   ├── api.ts          # Appels à l'API de la feature
│   │   ├── queries.ts      # Requêtes Pinia Colada de la feature
│   │   ├── columns.ts      # Colonnes des tableaux
│   │   ├── format.ts       # Mise en forme pour l'affichage
│   │   └── types.ts        # Types de la feature
│   └── etapes-recrutement/
│
├── components/             # Composants d'interface réutilisables
│   ├── base/               # Composants de base (CspButton, CspInput…)
│   ├── layout/             # Blocs de mise en page (CspAppShell, CspSidebar, CspPageContainer…)
│   └── ErrorBoundary.vue   # Composants techniques génériques, sans préfixe Csp, à la racine
│
├── composables/            # Composables techniques globaux, par catégorie
│   ├── async/              # useDebounce, useMinimumPending
│   ├── data/               # useTableSelection, useTextSearch
│   ├── dnd/                # Glisser-déposer
│   ├── navigation/         # useRouteTab, useUnsavedChanges
│   ├── storage/            # useDraft
│   └── ui/                 # useDisclosure, useDocumentTitle, useToast…
│
├── stores/                 # Requêtes et composables lus par plusieurs features
├── api/                    # Client HTTP, clés de requête, paramètres de chemin
├── utils/                  # Fonctions pures
├── types/                  # Types générés depuis le schéma OpenAPI interne (api.d.ts)
├── styles/                 # CSS global (tokens, variables)
├── stories/                # Pages Storybook (introduction, décisions de design)
└── test/                   # Configuration des tests, handlers MSW, fixtures
```

### Où placer le code

- Page métier montée par une route : `features/<feature>/views/*View.vue`
- Page de l'application sans logique métier : `views/*View.vue`
- Composant propre à une feature : `features/<feature>/components/`
- Composable propre à une feature : `features/<feature>/composables/`
- Appels à l'API d'une feature : `features/<feature>/api.ts`
- Requêtes d'une feature : `features/<feature>/queries.ts`
- Cadre de l'application : `app/App.vue`, autour de `CspAppShell`
- Configuration de l'application (navigation…) : `app/`, par exemple `navigation.ts`
- Composant de base générique (`Csp*`) : `components/base/`
- Bloc de mise en page générique (`Csp*`) : `components/layout/`
- Composant technique générique : `components/`, par exemple `ErrorBoundary`
- Composable technique réutilisable : `composables/<catégorie>/`
- Requête ou composable lu par plusieurs features : `stores/`

Le code métier est dans sa feature. Les dossiers racine contiennent seulement du code réutilisable sans métier, sauf les clés de requête, les paramètres de chemin, et les adresses et contrôles des documents d'une candidature dans `api/`, et les requêtes et composables de `stores/`, que décrit la section [Données du serveur](#données-du-serveur). La configuration de l'application (navigation) est dans `app/`. `app/App.vue` compose le cadre de l'application : il donne à `CspAppShell` la navigation, le nom de l'utilisateur et l'action de déconnexion.

### Ce qu'est une feature

Une feature est un domaine métier (`recrutements`, `etapes-recrutement`, `candidatures`). Elle contient seulement des vues et des composants métier, avec leurs composables, leurs requêtes, leurs appels à l'API et leurs types. Une feature fournit des vues et des composants, que `router/routes.ts` monte.

Ces éléments sont hors des features :

- une page sans logique métier (404, 403) : `views/` ;
- le cadre de l'application (barre latérale, navigation, utilisateur) : `app/App.vue` ;
- la configuration de la navigation : `app/navigation.ts` ;
- les briques génériques d'interface et de mise en page : `components/` ;
- la logique technique sans métier : `composables/`, `utils/`.

Règles entre features :

- Le dossier `features/shared/` est exclu. Un code métier commun à plusieurs features devient une feature, ou passe dans un dossier racine s'il est sans métier.
- Quand deux features ont besoin du même type ou du même composant métier, la feature qui le possède l'expose et l'autre l'importe : `candidatures` importe `EtapeRecrutement` de `etapes-recrutement`.
- `FEATURE_DEPENDENCIES`, dans `src/web/eslint.config.mjs`, déclare les features que chaque feature importe, et `no-restricted-imports` l'impose hors des tests. Une feature absente de cette liste n'importe aucune autre feature, et la configuration lève une erreur quand le graphe contient un cycle. Les dossiers racine n'importent aucune feature ; `app/` et `router/` peuvent importer toutes les features. Un import depuis une autre feature passe par l'alias `@/features/`.
- Le kit d'interface (`components/`) n'importe ni `api/`, ni `stores/`, ni `app/` : ses appelants lui passent les données et les actions par les props et les événements, et `no-restricted-imports` l'impose hors des tests. Le kit importe `utils/` et les composables qui n'importent ni `api/` ni `stores/`, comme `useSidebar`, `useToast`, `useColorMode`, `useDebounce` et les primitives du glisser-déposer.

Contrôle : ESLint (`no-restricted-imports`) pour les imports entre features et depuis le kit d'interface, la relecture pour le dossier d'un nouveau fichier.

### Cadre de l'application

Le cadre entoure `<RouterView>` une seule fois, dans `App.vue`, et les vues ne l'importent donc jamais :

```vue
<!-- app/App.vue -->
<template>
  <CspToaster>
    <CspAppShell
      :navigation="navigation"
      :user-name="displayName"
      @logout="logout"
    >
      <ErrorBoundary>
        <RouterView />
      </ErrorBoundary>
    </CspAppShell>
  </CspToaster>
</template>
```

Contrôle : la relecture.

## Routes

- `router/routes.ts` contient tout l'arbre des routes. L'imbrication suit l'URL : un parent sans composant regroupe ses enfants sous un préfixe de chemin.
- Les noms de routes sont dans `router/names.ts`. Les vues, les composants et la navigation y prennent leurs noms.
- Un ensemble de routes monté sous plusieurs parents est construit par une fonction, appelée une fois par parent, comme le panneau d'une candidature sous le kanban et sous la liste.
- Un onglet routé est toujours une route enfant qui monte sa propre vue, qui peut appartenir à une autre feature que son parent. Le parent rend `<router-view />` et ne choisit jamais lui-même le contenu de l'onglet. Une page le rend dans le slot `tab` de `CspPageContainer`, un panneau unique, commun à tous les onglets, qui reste monté d'un onglet à l'autre. Les sous-routes d'un onglet (`notes/nouvelle`, `messages/:conversationUuid`) sont des routes enfants de cet onglet. Un onglet dont l'état doit survivre à la visite d'un autre onglet est nommé dans l'`include` d'un `KeepAlive` dont la clé est l'entité de la page (`RecrutementView`).
- Une vue reçoit les paramètres de sa route en props : `props: true` quand l'adresse contient les paramètres que la vue déclare et aucun autre, ou une fonction qui choisit les paramètres déclarés quand l'adresse en contient d'autres, comme ceux des routes enfants. Une fonction de props peut aussi construire les props d'un composant d'onglet ; chaque valeur construite emploie `satisfies` avec le type de sa prop, pour que vue-tsc la contrôle.
- Une vue montée par une route donne le titre du document avec `useDocumentTitle`, de la partie la plus précise à la plus générale (`Notes - Alice Dupont`). Elle appelle `useHead` de [`@unhead/vue`](https://unhead.unjs.io/docs/vue/head/api/composables/use-head), et `App.vue` ajoute le nom du site par `titleTemplate`.

```ts
// router/routes.ts
{
  path: `:recrutementUuid${UUID}`,
  children: [
    {
      path: '',
      component: RecrutementView,
      props: paramsAsProps('organismeUuid', 'recrutementUuid'),
      children: [
        { path: 'activites', name: RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES['activites-et-taches'], component: ActivitesTachesView },
      ],
    },
  ],
}
```

Contrôle : `router/routes.test.ts` pour le composant qu'une route monte, vue-tsc pour les props construites avec `satisfies`, la relecture pour le reste.

## Composants

### Structure d'un composant monofichier

```vue
<script setup lang="ts">
// 1. Imports
import type { Tag } from '../types'
import { computed } from 'vue'

// 2. Props & Emits
const props = defineProps<{
  tag: Tag
  isEditable?: boolean
}>()

const emit = defineEmits<{
  remove: [tag: Tag]
}>()

// 3. State & computed
const label = computed(() => props.tag.name)

// 4. Functions
function handleRemove() {
  emit('remove', props.tag)
}
</script>

<template>
  <!-- Template -->
</template>

<style scoped>
/* Scoped styles */
</style>
```

Contrôle : ESLint (`import/first`, `vue/define-macros-order`, `vue/block-order`), la relecture pour l'ordre de l'état et des fonctions.

### Nom d'un composant

Une vue est un composant monté par le routeur : une page, un onglet ou un panneau. Elle est dans le dossier `views/` de sa feature et son nom finit par `View` ([ADR-013](../architecture-decisions/ADR-013-frontend-screen-granularity.md)). Un seul suffixe vaut pour toutes les vues, quel que soit leur rôle : un onglet qui devient une page garde son nom. L'arbre des routes donne le rôle :

- Page : montée par une route dans le cadre de l'application, elle rend `CspPageHeader` et `CspPageContainer` (`RecrutementView`). Selon la décision de design [« Ossature de page pilotée par la configuration »](../user-interface-decisions/DDR-002-configured-page-frame.md), ces deux composants dessinent le cadre de la page, et la page passe à `CspPageContainer` une largeur (`width`) parmi celles de la décision [« Largeur de contenu des pages »](../user-interface-decisions/DDR-005-page-content-width.md).
- Onglet : monté par une route enfant dans le `<router-view>` d'une page ou d'un panneau, et choisi par des onglets ou par un sélecteur comme kanban / liste (`ActivitesTachesView`).
- Panneau : monté par une route enfant qui ouvre un `CspDrawer` par-dessus la page, qui reste montée en dessous (`CandidaturePanelView`).

Une page ou un panneau donne le titre du document, un onglet ne le donne pas. Une vue rend une autre vue seulement par `<router-view>`, ou quand elle affiche une page d'erreur de `views/` (`ForbiddenView`, `NotFoundView`) dans sa zone de contenu.

Les autres composants d'une feature sont dans `components/`, et leur nom ne finit jamais par `View`. Les formes courantes ont leur suffixe :

- `Section` : un bloc d'une vue, sans route.
- `Dialog`, `Drawer`, `Popover` : un conteneur qu'une vue ouvre.
- `Form` : un formulaire placé dans un tiroir, une popover ou une boîte de dialogue.
- `List`, `Card`, `Column`, `Cell` : un élément d'une liste, d'un tableau ou d'un kanban.

Un composant sans forme de cette liste garde un nom qui dit ce qu'il fait (`CandidaturesToolbar`, `TagPicker`).

Le préfixe `Csp` est réservé aux composants du kit d'interface, dans `components/base/` et `components/layout/`.

Contrôle : `router/routes.test.ts` pour le dossier et le suffixe d'un écran, ESLint pour le nom d'un composant dans un template (`vue/component-name-in-template-casing`), la relecture pour les autres suffixes et le préfixe `Csp`.

### Props et événements

- Les props et les événements sont typés par `defineProps<T>()` et `defineEmits<T>()`.
- Une prop facultative prend un `?`, et une valeur par défaut si besoin.
- Un événement porte le nom de l'action, pas celui de l'événement du DOM : `save`, pas `click`.

Contrôle : ESLint (`vue/prop-name-casing`, `vue/custom-event-name-casing`, et `vue/require-explicit-emits` en avertissement) et vue-tsc pour les types, la relecture pour le nom d'un événement.

### Formulaire dans un tiroir ou une popover

- Le formulaire est un composant à part, placé dans le slot de `CspDrawer` ou de `CspPopover`. Le contenu du slot est démonté à la fermeture : le formulaire repart donc de ses props à chaque ouverture.
- Le parent remet à zéro l'état qu'il possède, comme un statut de recherche ou une erreur du serveur, dans la fonction qui ouvre ou ferme le tiroir.
- Le formulaire calcule ses erreurs par `computed`. Le parent passe au formulaire le refus du serveur par une prop (`emailError`, `rejectedSiret`).
- Un test rouvre le tiroir et vérifie que le formulaire est vide.

Contrôle : le test que demande cette section, et la relecture pour sa présence.

### Boîte de dialogue de confirmation

- La phrase qui demande la confirmation, ou qui explique ce que fait la boîte de dialogue, va dans la prop ou le slot `description` de `CspDialog`. La boîte de dialogue l'affiche en haut de son contenu et la relie par `aria-describedby` : un lecteur d'écran la lit avec le titre à l'ouverture.
- Un test vérifie la phrase avec `toHaveAccessibleDescription` sur la boîte de dialogue.

Contrôle : le test que demande cette section, et la relecture pour sa présence.

## Composables

Un composable regroupe une logique réutilisable, avec un état réactif.

### Où placer un composable

- Logique métier d'une feature : `features/<feature>/composables/`
- Logique technique sans métier, réutilisable partout : `composables/<catégorie>/`

L'[arborescence](#organisation-du-projet) donne les catégories des composables techniques globaux.

Un composable est technique s'il ne contient aucune connaissance du métier. Dès qu'il emploie une notion du domaine (recrutement, étape, candidature…), il va dans une feature.

### Quand créer un composable

- Logique employée par plusieurs composants : un composable.
- Logique complexe dans un seul composant : un composable, pour la lisibilité.
- Transformation simple de données : une fonction de `utils/`.

### Forme d'un composable

```ts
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

- Le nom commence par `use`.
- Le composable renvoie un objet qui expose l'état et les actions.

Contrôle : la relecture.

## Données du serveur

Les données du serveur passent par les requêtes de [Pinia Colada](https://pinia-colada.esm.dev/), et le front ne déclare aucun store Pinia (`defineStore`).

- Une feature déclare ses requêtes dans `features/<feature>/queries.ts` avec `defineQueryOptions`. Une requête prend sa clé dans `api/queryKeys.ts` et appelle une fonction de l'`api.ts` de la feature.
- Une vue ou un composable lit une requête avec `useQuery`. Un composable de la feature écrit avec `useMutation`, puis invalide les clés qu'il modifie (`queryCache.invalidateQueries`), comme `useTags`.
- `app/main.ts` règle les valeurs par défaut : une donnée reste fraîche cinq minutes, et une requête ne se relance pas quand la fenêtre reprend le focus.
- `stores/` contient les requêtes et les composables que lisent plusieurs features : l'utilisateur connecté (`useCurrentUser`), l'organisme de la route (`useRouteOrganisme`) et la requête du détail d'un organisme.

Contrôle : la relecture.

## Tests

L'[ADR-012](../architecture-decisions/ADR-012-frontend-testing-strategy.md) dit quoi tester et à quel niveau. Pour écrire un test :

- Un élément se trouve par son rôle et son nom accessible (`findByRole`, `getByRole`), comme le fait un lecteur d'écran.
- Les interactions passent par `setupUser()`, de `src/test/render.ts`.
- Le test vérifie ce qui est affiché, la route et les arguments de l'appel à l'API. Le titre d'un test nomme un comportement : `it('shows an error when the recrutements fail to load')`.
- `src/test/setup.ts` simule le compte connecté (`getMe`) avec un compte qui n'appartient à aucun organisme. Un test qui a besoin d'un organisme, d'un rôle ou d'un échec de chargement donne sa propre valeur à `vi.mocked(getMe)`.
- [Vitest](https://vitest.dev/config/mockreset) réinitialise chaque mock avant chaque test (`mockReset` dans `vite.config.ts`) : un mock retrouve l'implémentation donnée à `vi.fn()`, et une valeur donnée par un test précédent est perdue.
- Un test qui écrit par `console.warn` ou `console.error` échoue. Un test qui attend un message l'espionne avec `vi.spyOn(console, 'error').mockImplementation(() => {})` et vérifie l'appel.
- Un test vérifie une notification à l'écran : `withToaster(component, props)`, de `src/test/render.ts`, monte le composant dans `CspToaster`, et le test trouve le titre de la notification avec `findByRole('heading', { name })`. `src/test/setup.ts` ferme les notifications après chaque test.
- Les données employées par plusieurs fichiers de test vont dans `src/test/fixtures/`, typées avec les types de l'API.
- `features/recrutements/views/RecrutementView.test.ts` est le modèle d'une page, et `components/base/CspSearchBar/CspSearchBar.test.ts` celui d'un composant.
- [ESLint](https://eslint.org/docs/latest/) applique aux tests les règles Vue d'[`eslint-plugin-testing-library`](https://github.com/testing-library/eslint-plugin-testing-library), et refuse un test sauté, un test sans assertion, un `expect` dans une condition, un `expect` hors d'un test et un `expect` sans matcher.

Les tests répondent aux appels à l'API avec [Mock Service Worker](https://mswjs.io/docs/) :

- `src/test/server.ts` crée le serveur avec les handlers par défaut de chaque feature qui appelle l'API. `src/test/setup.ts` le démarre et remet ses handlers à zéro après chaque test.
- Les handlers par défaut d'une feature, et les fonctions qui construisent les autres réponses, sont dans `src/test/handlers/<feature>.ts`.
- Un test qui a besoin d'une autre réponse passe une de ces fonctions à `server.use(...)`.
- Une requête sans handler fait échouer le test.
- Une nouvelle feature qui appelle l'API a son fichier dans `src/test/handlers/`, ajouté à `src/test/server.ts`. ESLint refuse alors un `vi.mock` de son module `api`.
- `getMe`, dans `src/api/utilisateur.ts`, est le seul appel à l'API simulé comme une fonction.

`mise run front:test -- src/features/recrutements` lance un seul fichier ou dossier.

`mise run front:mutation -- recrutements` lance [Stryker](https://stryker-mutator.io/docs/stryker-js/introduction/) sur les fichiers TypeScript d'une feature : il modifie le code par petites étapes et relance les tests à chaque fois. Une mutation qui survit montre un comportement qu'aucun test ne protège. Une personne lit le rapport (`src/web/reports/mutation/index.html`) et choisit les mutations qui méritent un test.

Deux sortes de tests ouvrent l'ATS construit dans un navigateur, sur le vrai back et le jeu de démonstration, avec [Playwright](https://playwright.dev/python/docs/intro). Ce sont des tests Python, dans `src/web/tests/presentation/ats/` :

- `e2e/` suit les parcours critiques : ouverture de l'ATS avec une session valide ou invalide, déplacement d'une candidature, refus en lot, droits d'accès, étiquettes. Après une modification, un test recharge la page et vérifie que la modification est toujours là. Un élément employé par plusieurs parcours se trouve par `e2e/locators.py`. `mise run web:test:e2e -- tests/presentation/ats` les lance.
- `accessibility/` contrôle des pages et des boîtes de dialogue avec [axe](https://github.com/dequelabs/axe-core) : voir le [guide de l'accessibilité](../guides/accessibility_testing.md).

`sign_in(SUPERVISEUR)` ouvre une page connectée avec un compte du jeu de données, et `seed.py` nomme les comptes et les données.

Contrôle : ESLint (`eslint-plugin-testing-library`, les règles `test/*` et `csplab/no-api-module-mock`) et `src/test/setup.ts`, qui fait échouer un test qui écrit dans la console ou envoie une requête sans handler, la relecture pour le reste.

## Appels à l'API

### Où placer le code

- Client HTTP et gestion des erreurs : `api/client.ts`, `api/errors.ts`
- Modules d'API transverses, comme l'utilisateur connecté : `api/`
- Clés de requête : `api/queryKeys.ts`, un seul arbre qui suit les chemins de l'API, réparti en `organismeKeys`, `recrutementKeys` et `candidatureKeys`. Par exemple, `recrutementKeys.kanban(params)` vaut `['organismes', organismeUuid, 'recrutements', recrutementUuid, 'kanban']`. À chaque niveau, `root(params)` est le préfixe du sous-arbre et `detail(params)` la clé de la requête de détail : invalider `recrutementKeys.root(params)` invalide donc toutes les requêtes de ce recrutement ([Pinia Colada](https://pinia-colada.esm.dev/guide/query-keys.html)). Les requêtes d'une feature (`features/<feature>/queries.ts`) et leurs invalidations prennent leurs clés dans ces objets.
- Paramètres de chemin : `api/params.ts`. Les clés, les requêtes et les fonctions d'API qu'elles appellent prennent l'objet des paramètres tel quel.
- Appels propres à une feature : `features/<feature>/api.ts`

### Forme d'un appel

```ts
// features/tags/api.ts
import type { CreateTagPayload, Tag } from './types'
import type { OrganismeParams } from '@/api/params'
import { api } from '@/api/client'

export async function getTags({ organismeUuid }: OrganismeParams): Promise<Tag[]> {
  const { data } = await api.GET('/recruteur/organismes/{organisme_uuid}/parametres/tags', {
    params: { path: { organisme_uuid: organismeUuid } },
  })
  return data!.results
}

export async function createTag({ organismeUuid }: OrganismeParams, payload: CreateTagPayload): Promise<Tag> {
  const { data } = await api.POST('/recruteur/organismes/{organisme_uuid}/parametres/tags', {
    params: { path: { organisme_uuid: organismeUuid } },
    body: payload,
  })
  return data!
}
```

- Une fonction `async` exportée par endpoint.
- Les types viennent du schéma OpenAPI généré (`@/types/api`).
- Le client (`api`) gère le CSRF, la redirection vers la connexion et la traduction des erreurs.

Contrôle : vue-tsc avec les types générés, et la tâche `web:lint:types` de la CI, qui échoue quand `types/api.d.ts` diffère du schéma interne, la relecture pour la place d'un appel.

## TypeScript

### Types partagés

```ts
// features/tags/types.ts
import type { components } from '@/types/api'

export type Tag = components['schemas']['TagDetail']
export type CreateTagPayload = components['schemas']['CreateTag']
```

- Un type de l'API est un alias d'un schéma de `@/types/api`, généré depuis le schéma OpenAPI interne.
- Suffixe `Payload` pour le corps d'une requête.
- `interface` pour un objet que déclare le front.
- `type` pour une union ou un alias.

Contrôle : ESLint (`ts/consistent-type-definitions`), la relecture pour le suffixe.

## CSS

- `<style scoped lang="scss">` par défaut.
- BEM allégé pour les éléments et les modificateurs (`__element`, `--modifier`).
- Préfixe `csp-` pour les classes globales ou partagées entre composants, comme `.csp-btn` ou `.csp-input`.
- Variables CSS pour les tokens (couleurs, espacements).
- Pas de style global en dehors des tokens et des variables.

Contrôle : `styles/csp-variables.test.ts` pour les variables `--csp-*` (voir plus bas), la relecture pour le reste.

### Variables CSS

On nomme les variables CSS sur trois niveaux. Le principe de design est celui de la décision [« Un seul dessin par rôle »](../user-interface-decisions/DDR-007-one-design-per-role.md).

- Les primitives sont les tokens du DSFR, dans `styles/dsfr-tokens-options.css` et `styles/dsfr-tokens-decisions.css`, et les échelles du kit : `--csp-space-*`, `--csp-font-size-*`, `--csp-font-weight-*`, `--csp-line-height-*`, `--csp-z-*`, `--csp-motion-easing-*`, `--csp-motion-duration-*`.
- Le nom d'une variable de rôle suit la forme `--csp-<rôle>-<propriété>`, avec l'état en dernier (`-hover`, `-active`, `-drag`, `-drop`, `-current`, `-disabled`), comme `--csp-raised-shadow-hover`. Sa valeur est une primitive, une autre variable de rôle, ou une valeur écrite quand aucune échelle ne la donne, comme un rayon, une ombre ou une durée.
- Le nom d'une variable de composant suit la forme `--csp-<composant>-<partie>-<propriété>`, comme `--csp-kanban-column-padding`.

Ces formes de nom valent pour les variables qu'on ajoute.

- Un composant lit une variable de rôle quand la valeur a le même sens ailleurs dans l'interface, et une variable de composant quand la valeur appartient au composant. Un rôle a sa variable dès que deux composants écrivent la même valeur pour lui.
- `styles/csp-variables.css` déclare les variables de rôle et les variables de composant que lisent plusieurs composants, comme `--csp-kanban-*`, que lisent la colonne du kanban et son squelette. Un composant déclare une variable de composant qu'il est seul à lire.
- Une variable de rôle prend ses valeurs dans les feuilles de style de `styles/` : `styles/csp-variables.css` la déclare, thème sombre et media queries compris, et un composant la lit.
- Le commentaire au-dessus du bloc d'un rôle, dans `styles/csp-variables.css`, définit ce rôle.
- Un parent donne une valeur à une variable de composant de son enfant sur son propre sélecteur, comme `CandidaturePanelView.vue` donne `--csp-drawer-padding-inline` à `CspDrawer`. La variable est alors un réglage du composant enfant : l'enfant la lit avec une valeur de repli et ne la déclare pas.
- `styles/csp-variables.test.ts` échoue quand un nom `--csp-*` écrit dans un fichier `.vue`, `.ts`, `.css` ou `.scss` de `src/` n'a pas de déclaration, et quand un fichier hors de `styles/` déclare une variable de `styles/csp-variables.css`. Un nom qui finit par un tiret, comme `--csp-palette-`, compte comme déclaré quand une variable déclarée commence par lui.

### Imbrication en SCSS

L'imbrication s'arrête à deux niveaux. `&` sert pour les modificateurs et les pseudo-classes.

```vue
<style scoped lang="scss">
// Good: 2 levels max
.candidat-card {
  padding: var(--csp-space-4);
  background: var(--csp-surface-background);

  .header {
    display: flex;
  }

  &--highlighted {
    padding: var(--csp-space-6);
  }

  &:hover {
    background: var(--background-default-grey-hover);
  }
}
</style>
```

```scss
// Bad: too deep
.candidat-card {
  .header {
    .title {
      .icon {
        // 4 levels
      }
    }
  }
}
```

Des classes BEM ou à plat remplacent une imbrication profonde :

```scss
// Prefer this
.candidat-card {
}
.candidat-card__header {
}
.candidat-card__title {
}
.candidat-card__icon {
}
```

Contrôle : la relecture.

## Nommage

La langue des identifiants suit les [règles de nommage](identifier_naming.md).

- Fichiers Vue : PascalCase (`CandidatCard.vue`)
- Fichiers TS : camelCase (`useCandidat.ts`, `api.ts`)
- Noms de routes : kebab-case (`candidat-detail`)
- Événements émis : verbe en camelCase (`save`, `updateStatus`)
- Props booléennes : préfixe `is`, `has` ou `can` (`isEditable`, `hasError`)

Contrôle : ESLint pour les props et les événements (`vue/prop-name-casing`, `vue/custom-event-name-casing`), la relecture pour les noms de fichiers, les noms de routes, les props booléennes et la langue des identifiants.
