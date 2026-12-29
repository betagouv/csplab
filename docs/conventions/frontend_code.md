# Conventions de code du front

Règles d'écriture des composants, des composables, des types, des erreurs de l'API et des styles du front Vue. L'[organisation du front](frontend_organisation.md) dit où ranger chaque fichier.

ESLint impose l'ordre des blocs d'un composant et de ses macros, les imports en tête de fichier, la casse des props, des événements et des composants dans un template, et `interface` pour un objet. La personne qui relit une PR vérifie les autres règles. `mise run front:check` lance le lint, les types et les tests du front.

## Composants

- Un composant de feature hors de `views/` a un nom qui finit par la forme qu'il prend :
  - `Section` : un bloc d'une vue, sans route ;
  - `Dialog`, `Drawer`, `Popover` : un conteneur qu'une vue ouvre ;
  - `Form` : un formulaire placé dans un tiroir, une popover ou une boîte de dialogue ;
  - `List` : une liste ;
  - `Card`, `Column`, `Cell` : un élément d'un kanban ou d'un tableau.

  Un composant d'une autre forme a un nom qui dit ce qu'il fait (`CandidaturesToolbar`, `TagPicker`).
- Le préfixe `Csp` est réservé aux composants du kit.
- Les props et les événements sont typés par `defineProps<T>()` et `defineEmits<T>()`. Un événement porte le nom de l'action (`save`, `remove`), pas celui de l'événement du DOM.
- Un formulaire ouvert dans un `CspDrawer` ou un `CspPopover` est un composant à part, placé dans leur slot : il est démonté à la fermeture et repart de ses props à chaque ouverture. Le parent remet à zéro l'état qu'il possède, comme une erreur du serveur, dans la fonction qui ouvre ou ferme. Le formulaire calcule ses erreurs par `computed`, et reçoit le refus du serveur par une prop (`emailError`).
- La phrase d'une boîte de dialogue de confirmation va dans la prop ou le slot `description` de `CspDialog`, qui la relie par `aria-describedby`.
- Une story dispose ses exemples avec `StoryExamples`, en pile ou en rangée, et place un libellé au-dessus de chacun avec `StoryExample`. Storybook enregistre ces deux composants pour toutes les stories. Une story n'écrit ni classe utilitaire, ni attribut `style`, ni bloc `<style>` : elle emploie les composants du kit.

## Composables

- Le nom d'un composable commence par `use`. Un composable qui partage son état par `provide` et `inject` expose aussi une fonction `provide`, que le composant propriétaire de l'état appelle (`provideCandidaturesFilters` et `useCandidaturesFilters`).
- Un composable renvoie un objet qui expose l'état et les actions.

## Nommage

- La langue des identifiants suit les [règles de nommage](identifier_naming.md).
- Fichiers Vue en PascalCase (`CandidatureKanbanCard.vue`), fichiers TypeScript en camelCase (`useTags.ts`). Les tests et les stories d'un composant prennent son nom (`CspButton.stories.ts`). Un fichier de constantes prend le nom de son entité en kebab-case (`etape-recrutement.ts`).
- Noms de routes en kebab-case (`recrutement-candidatures-kanban`).

## TypeScript

- Un type de l'API est un alias d'un schéma de `@/types/api` : `export type Tag = components['schemas']['TagDetail']`.
- Le corps d'une requête a le suffixe `Payload` (`CreateTagPayload`).

## Erreurs de l'API

Les vues de l'ATS répondent à une erreur par `{ code, message, fields? }` (ADR dans l'issue #2598). Le front écrit ses propres textes à partir de `code` et n'affiche jamais `message`.

Les textes sont dans un seul catalogue, `ERROR_TEXTS` dans `constants/errors.ts`, avec un texte par code. Son type, `Record<ApiErrorCode, string>`, fait échouer la vérification des types tant qu'un code ajouté par le back n'a pas de texte : une PR du back qui ajoute un code ajoute aussi sa ligne.

```ts
import { errorText, hasErrorCode } from '@/api/errors';

addToast({ variant: 'error', title: 'L\'ajout de l\'utilisateur a échoué', description: errorText(submitError) });

if (hasErrorCode(submitError, 'siret_already_exists')) {
  siretError.value = 'Ce SIRET est déjà utilisé.';
}
```

- `errorText(error)` donne le texte du catalogue, ou un texte pour une erreur réseau ou une erreur inattendue.
- Une notification d'échec dit ce qui a échoué dans son titre, et pourquoi par `errorText(error)` dans sa description, dès que les vues appelées répondent dans ce format.
- Un écran écrit son propre texte seulement quand le contexte l'exige, par exemple sous un champ.
- On teste le code par `hasErrorCode`, pas le statut. `isHttpStatus` sert pour le 401, les pages 403 et 404, et le choix de garder une fenêtre ouverte : on la ferme sur une 4xx, on la garde ouverte sur une 5xx ou une erreur réseau.
- Les erreurs des champs sont dans `error.fields`, par nom de champ, avec les textes du back.

## États d'une zone de données

Une zone de données met en œuvre la décision [« États d'une zone de données »](../user-interface-decisions/UIDR-008-data-zone-states.md) avec les composants du kit :

- `CspAsyncSection` affiche le squelette de son slot `skeleton` pendant le chargement, puis l'erreur ou le contenu. Sa prop `minHeight` fixe la hauteur minimale du contenu attendu, à ajuster quand ce contenu évolue. `CspAsyncSection` annonce le chargement aux lecteurs d'écran (`role="status"`).
- `useMinimumPending` garde le squelette affiché pendant une durée minimale.
- `CspErrorState` affiche l'erreur et l'annonce (`role="alert"`). Son slot `action`, ou `error-action` dans `CspAsyncSection`, contient le moyen d'en sortir, par exemple un bouton qui appelle le `refetch` de la requête.
- `CspEmptyState` affiche l'état vide, avec l'action qui y remédie dans son slot `action`.

## Largeur d'une page

`CspPageContainer` reçoit la largeur du contenu par sa prop `width`, selon les décisions [« Largeur de contenu des pages »](../user-interface-decisions/UIDR-005-page-content-width.md) et [« Une largeur pour les tableaux très larges »](../user-interface-decisions/UIDR-010-very-wide-tables-width.md) :

- `reading` pour la lecture ;
- `wide`, par défaut, pour les tableaux denses ;
- `large` pour les tableaux très larges ;
- `full` pour une surface qui défile dans sa zone.

Les largeurs et la gouttière sont les variables `--csp-page-container-*` de `styles/csp-variables.css`. `CspPageContainer` déclare le conteneur `page` : un composant adapte sa mise en page par `@container page`, et une colonne latérale passe sous le contenu principal à `max-width: 64rem`.

## CSS

- Un composant a un bloc `<style scoped lang="scss">`. Reka ne transmet pas l'attribut des styles scoped au contenu d'un menu, d'un popover, d'une liste de choix, d'une infobulle ou d'une notification : ces règles vont dans un bloc sans `scoped`, dont chaque sélecteur commence par la classe du composant.
- Les classes suivent un BEM allégé (`__element`, `--modifier`). Les classes du kit ont le préfixe `csp-`.
- Hors de ces blocs, seul `styles/` contient des styles globaux.
- L'imbrication SCSS s'arrête à deux niveaux. `&` sert pour les modificateurs et les pseudo-classes, et une classe BEM à plat remplace un niveau de plus.
- En contraste élevé (`forced-colors: active`), le navigateur retire les ombres et donne aux fonds la couleur de la page. Un contour tracé par une ombre reçoit le mixin `contour` de `styles/forced-colors.scss`, un état marqué par un fond reçoit le mixin `fill`.

### Variables CSS

On nomme les variables CSS sur trois niveaux, selon la décision [« Un seul dessin par rôle »](../user-interface-decisions/UIDR-007-one-design-per-role.md).

- Les primitives sont les tokens du DSFR (`styles/dsfr-tokens-options.css`, `styles/dsfr-tokens-decisions.css`) et les échelles du kit : `--csp-space-*`, `--csp-font-size-*`, `--csp-font-weight-*`, `--csp-line-height-*`, `--csp-z-*`, `--csp-motion-easing-*`, `--csp-motion-duration-*`.
- Le nom d'une variable de rôle suit la forme `--csp-<rôle>-<propriété>`, avec l'état en dernier (`--csp-raised-shadow-hover`). Sa valeur est une primitive, une autre variable de rôle, ou une valeur écrite quand aucune échelle ne la donne.
- Le nom d'une variable de composant suit la forme `--csp-<composant>-<partie>-<propriété>` (`--csp-kanban-column-padding`).

- Un composant lit une variable de rôle quand la valeur a le même sens ailleurs dans l'interface, et une variable de composant quand la valeur lui appartient. Un rôle a sa variable dès que deux composants écrivent la même valeur pour lui.
- `styles/csp-variables.css` déclare les variables de rôle, avec le thème sombre et les media queries, et les variables de composant que lisent plusieurs composants. Le commentaire au-dessus du bloc d'un rôle définit ce rôle. Un composant déclare une variable de composant qu'il est seul à lire.
- Un parent règle une variable de composant de son enfant sur son propre sélecteur, comme `CandidaturePanelView.vue` règle `--csp-drawer-padding-inline` pour `CspDrawer`. L'enfant la lit avec une valeur de repli et ne la déclare pas.

`styles/csp-variables.css` déclare le mouvement de chaque rôle dans une variable `--csp-motion-*`, selon la décision [« Mouvement réglé par rôle »](../user-interface-decisions/UIDR-004-motion-by-role.md). Les animations, tirées de `styles/motion.css`, et les durées sont dans la media query `prefers-reduced-motion: no-preference`. Hors de cette media query, une animation vaut `none` et une durée `0ms`, sauf `--csp-motion-raised-drop`, le contour de la carte déposée. `CspToast` garde le balayage qui ferme une notification. Un composant animé lit une variable de rôle, ou en ajoute une dans `styles/csp-variables.css`.

`styles/csp-variables.test.ts` échoue quand un nom `--csp-*` écrit dans `src/` n'a pas de déclaration, et quand un fichier hors de `styles/` déclare une variable de `styles/csp-variables.css`.

La règle ESLint `csplab/no-raw-style-value` (`src/web/eslint/no-raw-style-value.mjs`) signale en avertissement un composant qui écrit en valeur une taille de police, une graisse ou un rayon, hors de `styles/`. Un cercle (`50%`) et un rayon nul passent.
