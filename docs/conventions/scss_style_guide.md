# Guide de style SCSS

Règles d'écriture du SCSS des pages rendues par Django, dont les styles sont dans `src/web/presentation/assets/styles/`. Les composants Vue de `src/web/frontend` suivent la [section CSS des conventions de code du front](frontend_code.md#css).

## Structure

Les styles emploient les modules Sass, `@use` et `@forward`. Chaque partial importe le module `abstracts` :

```scss
@use "../abstracts" as *;
```

## Imbrication

- États et pseudo-classes : `&`.
- Éléments BEM : le sélecteur complet, pour qu'une recherche le trouve.

```scss
.csplab-card {
  // base styles

  &:hover { ... }
  &[data-active="true"] { ... }

  .csplab-card__title { ... }
  .csplab-card__content { ... }
}
```

## Variables

- Couleurs du [DSFR](https://www.systeme-de-design.gouv.fr/version-courante/fr/fondamentaux/couleurs/utilisation-des-couleurs-dans-le-dsfr) : les propriétés CSS du DSFR, comme `var(--text-title-blue-france)`.
- Couleurs propres au projet : `_colors.scss`, comme `$spinner-track-color`.
- Espacements : `_spacing.scss`, comme `$sp-2w` (1rem).
- Points de rupture : `_breakpoints.scss`, comme `$md` (48em).

## Espacements

Les unités du DSFR valent `v` = 0.25rem et `w` = 0.5rem. Extrait de l'échelle :

- `$sp-1v` : 0.25rem
- `$sp-1w` : 0.5rem
- `$sp-2w` : 1rem
- `$sp-3w` : 1.5rem
- `$sp-4w` : 2rem

## Points de rupture

```scss
@include md { ... }     // ≥ 48em
@include lt-md { ... }  // < 48em
```

## Classes utilitaires

Les classes utilitaires du DSFR, copiées dans `vendors/`, donnent les espacements de mise en page :

```html
<div class="fr-stack-3w">  <!-- vertical spacing -->
<div class="fr-gap-2w">    <!-- flex/grid gap -->
```

## Nommage

- Composants, en BEM : `.csplab-{bloc}__{élément}--{modificateur}`
- Animations (`@keyframes`) : `csplab-{nom-de-l-animation}`
- Partials : préfixe `_`, comme le veut Sass
