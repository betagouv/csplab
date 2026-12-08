# Frontend Conventions

Vue.js guidelines. The [mise guide](../guides/mise.md) gives the commands that run and check the frontend.

## Project Structure

The project **is** the ATS, so there is no top-level `ats/` feature. Business code is split into features; reusable business-agnostic code lives in root folders. [ADR-010](../architecture-decisions/ADR-010-frontend-location.md) sets the place of the frontend, `src/web/frontend`.

```
src/web/frontend/src/
├── app/                    # Bootstrap & app config (main.ts, App.vue, navigation.ts, icons)
├── router/                 # Route tree (routes.ts), shared route names (names.ts), shared breadcrumb items (breadcrumb.ts)
├── views/                  # App-level pages WITHOUT business logic (NotFound, Forbidden)
│
├── features/               # Business modules (self-contained): business views & components ONLY
│   ├── recrutements/
│   │   ├── views/          # Views mounted by the router (*View.vue)
│   │   ├── components/     # Feature-specific components
│   │   ├── composables/    # Feature-specific hooks
│   │   ├── constants/      # Feature-specific constants
│   │   ├── utils/          # Feature-specific helpers
│   │   ├── api.ts          # Feature API calls
│   │   ├── columns.ts      # Table columns
│   │   ├── format.ts       # Display formatting
│   │   └── types.ts        # Feature types
│   └── etapes-recrutement/
│
├── components/             # Reusable UI components
│   ├── base/               # UI primitives (CspButton, CspInput…)
│   ├── layout/             # Layout blocks (CspAppShell, CspSidebar, CspPageContainer…)
│   └── ErrorBoundary.vue   # Generic technical components (non-Csp) live at the root
│
├── composables/            # Global TECHNICAL composables
│   ├── async/              # useDebounce, useMinimumPending
│   ├── data/               # useTableSelection, useTextSearch
│   ├── dnd/                # Drag & drop
│   ├── navigation/         # useRouteTab, useUnsavedChanges
│   ├── storage/            # useDraft
│   └── ui/                 # useDisclosure, useSidebar, useToast, useColorMode
│
├── stores/                 # Global Pinia stores (session, ui)
├── api/                    # HTTP client, query keys, path parameters
├── utils/                  # Pure helpers
├── types/                  # Types generated from the internal OpenAPI schema (api.d.ts)
├── styles/                 # Global CSS (tokens, variables)
├── stories/                # Storybook pages (introduction, design decisions)
└── test/                   # Test setup, MSW handlers, fixtures
```

### Where does the code go?

- Business route-level page: `features/<feature>/views/*View.vue`
- App-level page (no business logic): `views/*View.vue`
- Feature-specific component: `features/<feature>/components/`
- Feature-specific hook: `features/<feature>/composables/`
- Feature API calls: `features/<feature>/api.ts`
- Concrete app shell: `app/App.vue`, around `CspAppShell`
- App config (navigation…): `app/` (e.g. `navigation.ts`)
- Generic UI ingredient (`Csp*`): `components/base/`
- Generic layout block (`Csp*`): `components/layout/`
- Generic technical component: `components/` (e.g. `ErrorBoundary`)
- Technical reusable hook: `composables/<category>/`
- Global store: `stores/`

Business code lives in its feature. Root folders hold only reusable, business-agnostic code, except the query keys, path parameters, and the addresses and checks of candidature documents in `api/`. App config (navigation) lives in `app/`. `app/App.vue` composes the app shell: it gives `CspAppShell` the navigation, the user's name and the logout action.

### What is (and isn't) a feature

A feature is a **business domain** (`recrutements`, `etapes-recrutement`, `candidatures`). It contains only business views and business components (with their composables, api, types). A feature provides views and components; `router/routes.ts` mounts them.

The following are **not** features:

- A page with no business logic (404, 403): `views/`
- The concrete app shell (sidebar + nav + user): `app/App.vue`
- App navigation config: `app/navigation.ts`
- Generic UI / layout building blocks: `components/`
- Technical, business-agnostic logic: `composables/`, `utils/`

- **There is no `features/shared/`.** Cross-feature business code either becomes its own feature, or is promoted to a root folder if it is business-agnostic.
- When two features need the same *business* type or component, the owning feature exposes it and the other imports it (e.g. `candidatures` imports `EtapeRecrutement` from `etapes-recrutement`).
- `FEATURE_DEPENDENCIES` in `src/web/eslint.config.mjs` declares the features each feature imports, and `no-restricted-imports` enforces it outside tests. A feature missing from it imports no other feature, and the configuration throws when the graph has a cycle. Root folders import no feature; `app/` and `router/` may import any feature. An import from another feature uses the `@/features/` alias.
- The UI kit (`components/`) imports no `api/`, `stores/` or `app/`: its callers pass it data and actions through props and events, and `no-restricted-imports` enforces it outside tests. The kit imports `utils/` and the composables that read neither the API nor a store, such as `useSidebar`, `useToast`, `useColorMode`, `useDebounce` and the drag and drop primitives.

Checked by: ESLint (`no-restricted-imports`) for the imports between features and from the UI kit; the reviewer checks the folder of a new file.

### App shell

The shell wraps `<RouterView>` **once** (in `App.vue`), so views never import it themselves:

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

Checked by: the reviewer.

## Routing

- `router/routes.ts` holds the whole route tree. Nesting follows the URL: a parent without component groups its children under a path prefix.
- Route names live in `router/names.ts`. Views, components and the navigation import names from there.
- A set of routes mounted under several parents is built by a function called once per parent, like the candidature panel under the kanban and the list.
- A routed tab is always a child route that mounts its own view, which can belong to another feature than its parent. The parent renders `<router-view />` and never picks the tab content itself; a page renders it in the `tab` slot of `CspPageContainer`, a single panel shared by all tabs that stays mounted from one tab to the next. The sub-routes of a tab (`notes/nouvelle`, `messages/:conversationUuid`) are child routes of that tab. A tab whose state must survive a visit to another tab is named in the `include` of a `KeepAlive` keyed by the page's entity (`RecrutementView`).
- A view receives its route params as props: `props: true` when the location carries the params the view declares and no others, or a function that picks the declared params when the location carries others, such as the params of child routes. A props function can also build the props of a tab component; each built prop value uses `satisfies` with its prop type so that vue-tsc checks it.
- A route-level view sets the document title with `useDocumentTitle`, from the most specific part to the most general (`Notes - Alice Dupont`). It calls `useHead` from [`@unhead/vue`](https://unhead.unjs.io/docs/vue/head/api/composables/use-head); `App.vue` adds the site name through `titleTemplate`.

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

Checked by: `router/routes.test.ts` for the component a route mounts, vue-tsc for the props built with `satisfies`; the reviewer checks the rest.

## Components

### SFC Structure

```vue
<script setup lang="ts">
// 1. Imports
import { ref, computed } from 'vue';
import type { Candidat } from './types';

// 2. Props & Emits
const props = defineProps<{
  candidat: Candidat;
  editable?: boolean;
}>();

const emit = defineEmits<{
  save: [candidat: Candidat];
  cancel: [];
}>();

// 3. State & computed
const isLoading = ref(false);
const fullName = computed(() => `${props.candidat.firstName} ${props.candidat.lastName}`);

// 4. Functions
function handleSave() {
  emit('save', props.candidat);
}
</script>

<template>
  <!-- Template -->
</template>

<style scoped>
/* Scoped styles */
</style>
```

Checked by: ESLint (`import/first`, `vue/define-macros-order`, `vue/block-order`); the reviewer checks the order of state and functions.

### Component Naming

A **view** is a component mounted by the router: a page, a tab or a panel. It lives in the `views/` folder of its feature and its name ends with `View` ([ADR-013](../architecture-decisions/ADR-013-frontend-screen-granularity.md)). One suffix covers every view, whatever its role: a tab that becomes a page keeps its name. The route tree gives the role:

- Page: mounted by a route under the shell, renders `CspPageHeader` and `CspPageContainer` (`RecrutementView`). [DDR-002](../user-interface-decisions/DDR-002-configured-page-frame.md) gives the page frame to these layout components, and a page chooses its `width` among the widths of [DDR-005](../user-interface-decisions/DDR-005-page-content-width.md).
- Tab: mounted by a child route in the `<router-view>` of a page or a panel, chosen by tabs or by a selector such as kanban / list (`ActivitesTachesView`).
- Panel: mounted by a child route that opens a `CspDrawer` over the page, which stays mounted underneath (`CandidaturePanelView`).

A page or a panel sets the document title, a tab does not. A view does not render another view, except through `<router-view>` and except the error pages of `views/` (`ForbiddenView`, `NotFoundView`), which a page renders instead of its content.

Any other feature component lives in `components/` and its name never ends with `View`. Common shapes have their suffix:

- `Section`: a non-routed block of a view.
- `Dialog`, `Drawer`, `Popover`: a container a view opens.
- `Form`: a form placed in a drawer, a popover or a dialog.
- `List`, `Card`, `Column`, `Cell`: an item of a list, a table or a kanban.

A component with no listed shape keeps a name that says what it does (`CandidaturesToolbar`, `TagPicker`).

The `Csp` prefix is reserved for the components of the UI kit, in `components/base/` and `components/layout/`.

Checked by: `router/routes.test.ts` for the folder and the suffix of a screen, ESLint for the name of a component in a template (`vue/component-name-in-template-casing`); the reviewer checks the other suffixes and the `Csp` prefix.

### Props & Emits

- Always type with `defineProps<T>()` and `defineEmits<T>()`
- Optional props with `?` and default value if needed
- Emits: name the action, not the DOM event (`save` not `click`)

Checked by: ESLint (`vue/prop-name-casing`, `vue/custom-event-name-casing`, and `vue/require-explicit-emits` as a warning) and vue-tsc for the types; the reviewer checks the name of an event.

### Forms in a drawer or popover

- Put the form in its own component, placed in the slot of `CspDrawer` or `CspPopover`. The slot content is unmounted on close, so the form starts from its props at each opening.
- The parent resets the state it owns, such as a search status or a server error, in the function that opens or closes the drawer.
- Derive errors with `computed`. The parent passes a server rejection to the form as a prop (`emailError`, `rejectedSiret`).
- A test reopens the drawer and checks that the form is empty.

Checked by: the test this section asks for; the reviewer checks that it exists.

### Confirmation dialogs

- The sentence that asks for the confirmation, or explains what the dialog does, goes in the `description` prop or slot of `CspDialog`. The dialog shows it at the top of its body and links it with `aria-describedby`, so a screen reader reads it with the title when the dialog opens.
- A test checks the sentence with `toHaveAccessibleDescription` on the dialog.

Checked by: the test this section asks for; the reviewer checks that it exists.

## Composables

A composable encapsulates reusable logic with reactive state.

### Where to Place a Composable

- Business logic of a feature: `features/<feature>/composables/`
- Technical, business-agnostic (reused anywhere): `composables/<category>/`

Global technical composables are grouped by category to avoid a flat dumping ground:

- `composables/async/`: `useDebounce`, `useMinimumPending`
- `composables/data/`: `useTableSelection`, `useTextSearch`
- `composables/dnd/`: drag & drop primitives
- `composables/navigation/`: `useRouteTab`, `useUnsavedChanges`
- `composables/storage/`: `useDraft`
- `composables/ui/`: `useDisclosure`, `useSidebar`, `useToast`, `useColorMode`

A composable is "technical" only if it contains **no** business/domain knowledge. As soon as it references a domain concept (recrutement, étape, candidature…), it belongs to a feature.

### When to Create a Composable

- Logic reused in 2+ components: a composable
- Complex logic in a single component: a composable (for clarity)
- State shared between non-parent components: a Pinia store
- Simple data transformation: a `utils/` function

### Convention

```ts
// features/candidatures/composables/useCandidat.ts
import { ref, computed } from 'vue';
import type { Candidat } from '../types';

export function useCandidat(id: string) {
  const candidat = ref<Candidat | null>(null);
  const isLoading = ref(false);
  const error = ref<Error | null>(null);

  async function fetch() {
    isLoading.value = true;
    // ...
  }

  return {
    candidat,
    isLoading,
    error,
    fetch,
  };
}
```

- `use` prefix
- Return an object (no destructuring of the return)
- Expose state + actions

Checked by: the reviewer.

## Stores (Pinia)

### When to Use a Store

| Situation                                 | Solution                           |
| ----------------------------------------- | ---------------------------------- |
| Local component state                     | Local `ref()`                      |
| State shared parent → children            | Props                              |
| State shared between unrelated components | **Store**                          |
| Persistent state (user session)           | **Store**                          |
| API data cache                            | **Store** or composable with cache |

### Convention

```ts
// features/candidatures/stores/candidats.ts
import { defineStore } from 'pinia';
import { ref, computed } from 'vue';

export const useCandidatsStore = defineStore('candidats', () => {
  const items = ref<Candidat[]>([]);
  const isLoading = ref(false);

  const count = computed(() => items.value.length);

  async function fetchAll() {
    // ...
  }

  return { items, isLoading, count, fetchAll };
});
```

- Use **setup stores** (Composition API)
- One store per entity/domain, not per component
- `use*Store` prefix
- **Location**: a store tied to a feature lives in `features/<feature>/stores/`; a cross-cutting store (session, UI, current user) lives in the root `stores/`.

## Testing

[ADR-012](../architecture-decisions/ADR-012-frontend-testing-strategy.md) sets what to test and at which level. When writing a test:

- Find an element by its role and accessible name (`findByRole`, `getByRole`), as a screen reader does.
- Interact through `setupUser()` from `src/test/render.ts`.
- Assert what is displayed, the route and the arguments of the API call. A test title names a behavior: `it('shows an error when the recrutements fail to load')`.
- `src/test/setup.ts` mocks the signed-in account (`getMe`) with one that belongs to no organisme. A test that needs an organisme, a role or a failed load sets its own `vi.mocked(getMe)` value.
- [Vitest](https://vitest.dev/config/mockreset) resets every mock before each test (`mockReset` in `vite.config.ts`): a mock gets back the implementation given to `vi.fn()`, and a value set by a previous test does not carry over.
- A test that writes with `console.warn` or `console.error` fails. A test that expects a message spies on it with `vi.spyOn(console, 'error').mockImplementation(() => {})` and asserts the call.
- A test checks a notification on screen: `withToaster(component, props)` from `src/test/render.ts` mounts the component inside `CspToaster`, and the test finds the title of the toast with `findByRole('heading', { name })`. `src/test/setup.ts` dismisses the toasts after each test.
- Data used by several test files goes in `src/test/fixtures/`, typed with the API types.
- Follow `features/recrutements/views/RecrutementView.test.ts` for a page and `components/base/CspSearchBar/CspSearchBar.test.ts` for a component.
- [ESLint](https://eslint.org/docs/latest/) applies the Vue rules of [`eslint-plugin-testing-library`](https://github.com/testing-library/eslint-plugin-testing-library) to the tests and refuses a skipped test, a test without assertion, an `expect` inside a condition, an `expect` outside a test and an `expect` without a matcher.

Tests answer API calls with [Mock Service Worker](https://mswjs.io/docs/):

- `src/test/server.ts` creates the server with the default handlers of each feature that calls the API. `src/test/setup.ts` starts it and resets the handlers after each test.
- The default handlers of a feature and the factories for other answers are in `src/test/handlers/<feature>.ts`.
- A test that needs another answer passes a factory to `server.use(...)`.
- A request without a handler fails the test.
- A new feature that calls the API gets its file in `src/test/handlers/`, added to `src/test/server.ts`. ESLint then refuses a `vi.mock` of its `api` module.
- `getMe`, in `src/api/utilisateur.ts`, is the one API call mocked as a function.

One file or folder runs with `mise run front:test -- src/features/recrutements`.

`mise run front:mutation -- recrutements` runs [Stryker](https://stryker-mutator.io/docs/stryker-js/introduction/) on the TypeScript files of a feature: it changes the code one small step at a time and reruns the tests. A mutation that survives shows a behavior that no test protects. A person reads the report (`src/web/reports/mutation/index.html`) and chooses the mutations that deserve a test.

Two kinds of tests open the built ATS in a browser, on the real back end and the demo dataset, with [Playwright](https://playwright.dev/python/docs/intro). They are Python tests, in `src/web/tests/presentation/ats/`:

- `e2e/` follows the critical journeys: opening the ATS with a valid or an invalid session, moving a candidature, refusing in batch, access rights, tags. After a change, a test reloads the page and checks that the change is still there. An element used by several journeys is found through `e2e/locators.py`. `mise run web:test:e2e -- tests/presentation/ats` runs them.
- `accessibility/` checks pages and dialogs with [axe](https://github.com/dequelabs/axe-core): see the [accessibility guide](../guides/accessibility_testing.md).

`sign_in(SUPERVISEUR)` opens a page signed in as an account of the dataset, and `seed.py` names the accounts and the data.

Checked by: ESLint (`eslint-plugin-testing-library`, the `test/*` rules and `csplab/no-api-module-mock`) and `src/test/setup.ts`, which fails a test that writes to the console or sends a request without a handler; the reviewer checks the rest.

## API Calls

### Where to Place Code

- HTTP client + error handling: `api/client.ts`, `api/errors.ts`
- Cross-cutting API modules (e.g. current user): `api/`
- Query keys: `api/queryKeys.ts`, one tree that follows the API paths, split into `organismeKeys`, `recrutementKeys` and `candidatureKeys`: `recrutementKeys.kanban(params)` is `['organismes', organismeUuid, 'recrutements', recrutementUuid, 'kanban']`. At each level, `root(params)` is the prefix of the subtree and `detail(params)` the key of the detail query, so invalidating `recrutementKeys.root(params)` invalidates every query of that recrutement ([Pinia Colada](https://pinia-colada.esm.dev/guide/query-keys.html)). The queries of a feature (`features/<feature>/queries.ts`) and its invalidations take their keys from these objects.
- Path parameters: `api/params.ts`. Keys, queries and the API functions they call take the params object as is.
- Feature-specific calls: `features/<feature>/api.ts`

### Convention

```ts
// features/candidatures/api.ts
import { api } from '@/api/client';
import type { Candidat } from './types';

export async function getCandidats(): Promise<Candidat[]> {
  const { data } = await api.GET('/candidats');
  return data!;
}

export async function getCandidat(uuid: string): Promise<Candidat> {
  const { data } = await api.GET('/candidats/{uuid}', {
    params: { path: { uuid } },
  });
  return data!;
}
```

- One exported `async` function per endpoint
- Types come from the generated OpenAPI schema (`@/types/api`)
- The client (`api`) handles CSRF, auth redirect and error mapping

Checked by: vue-tsc against the generated types, and the CI task `web:lint:types`, which fails when `types/api.d.ts` differs from the internal schema; the reviewer checks the place of a call.

## TypeScript

### Shared Types

```ts
// features/candidatures/types.ts
export interface Candidat {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
}

export interface CreateCandidatDto {
  firstName: string;
  lastName: string;
  email: string;
}
```

- `interface` for objects
- `type` for unions/aliases
- `Dto` suffix for API payloads

## CSS

- `<style scoped lang="scss">` by default
- BEM light for elements and modifiers ( `__element`, `--modifier`)
- Use `csp-` prefix for global or shared component classes (e.g., `.csp-btn`, `.csp-input`)
- CSS variables for tokens (colors, spacing)
- No global styles except tokens and variables

Checked by: `styles/csp-variables.test.ts` for the `--csp-*` variables (see below); the reviewer checks the rest.

### CSS variables

We name CSS variables on three levels. The design principle is [DDR-007, « Un seul dessin par rôle »](../user-interface-decisions/DDR-007-one-design-per-role.md).

- Primitives are the DSFR tokens, in `styles/dsfr-tokens-options.css` and `styles/dsfr-tokens-decisions.css`, and the scales of the kit: `--csp-space-*`, `--csp-font-size-*`, `--csp-font-weight-*`, `--csp-line-height-*`, `--csp-z-*`, `--csp-motion-easing-*`, `--csp-motion-duration-*`.
- A role variable is named `--csp-<role>-<property>`, with the state last (`-hover`, `-active`, `-drag`, `-drop`, `-current`, `-disabled`), as in `--csp-raised-shadow-hover`. Its value is a primitive, another role variable, or a written value when no scale gives it, such as a radius, a shadow or a duration.
- A component variable is named `--csp-<component>-<part>-<property>`, as in `--csp-kanban-column-padding`.

We apply these name forms to the variables we add.

- A component reads a role variable when the value has the same meaning elsewhere in the interface, and a component variable when the value belongs to the component. A role gets a variable when at least two components write the same value for it.
- We declare in `styles/csp-variables.css` the role variables and the component variables that more than one component reads, such as `--csp-kanban-*`, read by the kanban column and its skeleton. A component declares a component variable that it alone reads.
- A role variable takes its values from the stylesheets of `styles/`: `styles/csp-variables.css` declares it, dark theme and media queries included, and a component reads it.
- The comment above the block of a role in `styles/csp-variables.css` defines that role.
- A parent sets a component variable of its child on its own selector, as `CandidaturePanelView.vue` sets `--csp-drawer-padding-inline` for `CspDrawer`. The variable is then the setting interface of the child component: the child reads it with a fallback value and does not declare it.
- `styles/csp-variables.test.ts` fails when a `--csp-*` name written in a `.vue`, `.ts`, `.css` or `.scss` file of `src/` has no declaration, and when a file outside `styles/` declares a variable of `styles/csp-variables.css`. A name ending with a hyphen, such as `--csp-palette-`, counts as declared when a declared variable starts with it.

### SCSS Nesting

Limit nesting to **2 levels max**. Use `&` for modifiers and pseudo-classes.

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

Use BEM or flat classes instead of deep nesting:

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

Checked by: the reviewer.

## Naming

We write identifiers in English, except the terms that the [domain glossary](../domain/domain_glossary.md) keeps in French.

- Vue files: PascalCase (`CandidatCard.vue`)
- TS files: camelCase (`useCandidat.ts`, `api.ts`)
- Route names: kebab-case (`candidat-detail`)
- Emitted events: camelCase verb (`save`, `updateStatus`)
- Boolean props: `is/has/can` prefix (`isEditable`, `hasError`)

Checked by: ESLint for props and events (`vue/prop-name-casing`, `vue/custom-event-name-casing`); the reviewer checks file names, route names, boolean props and the language of identifiers.
