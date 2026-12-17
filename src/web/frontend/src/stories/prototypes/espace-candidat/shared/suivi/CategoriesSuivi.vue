<script setup lang="ts">
import type { CategorieId } from '../../data/suiviMock'

defineProps<{
  categories: { id: CategorieId, label: string, total: number }[]
}>()

const active = defineModel<CategorieId>({ required: true })
</script>

<template>
  <nav
    class="categories"
    aria-label="Filtrer par état"
  >
    <button
      v-for="categorie in categories"
      :key="categorie.id"
      type="button"
      class="categories__bouton"
      :class="{
        'categories__bouton--active': categorie.id === active,
        'categories__bouton--archivees': categorie.id === 'archivees',
      }"
      :aria-current="categorie.id === active ? 'true' : undefined"
      @click="active = categorie.id"
    >
      <span>{{ categorie.label }}</span>
      <span class="categories__total">{{ categorie.total }}</span>
    </button>
  </nav>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

// Mobile : pastilles qui défilent horizontalement, « Toutes (5) ».
.categories {
  display: flex;
  gap: var(--csp-space-2);
  // Place pour l'anneau de focus, que le défilement couperait.
  margin: 0 calc(-1 * var(--csp-space-4));
  padding: var(--csp-space-1) var(--csp-space-4);
  overflow-x: auto;
  scrollbar-width: none;
}

.categories__bouton {
  display: flex;
  flex-shrink: 0;
  gap: 0.25em;
  padding: 0.125rem var(--csp-space-2);
  border: none;
  border-radius: 0.75rem;
  background-color: var(--background-default-grey-hover);
  font: inherit;
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-default-grey);
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: 1px;
  }
}

.categories__bouton--active {
  background-color: var(--background-action-low-blue-france);
}

@include bp.below(bp.$md) {
  .categories__total {
    &::before {
      content: '(';
    }

    &::after {
      content: ')';
    }
  }
}

// Ordinateur : colonne de gauche avec compteurs.
@include bp.from(bp.$md) {
  .categories {
    flex-direction: column;
    gap: var(--csp-space-1);
    width: 15rem;
    flex-shrink: 0;
    margin: 0;
    padding: 0;
    overflow: visible;
  }

  .categories__bouton {
    position: relative;
    align-items: center;
    justify-content: space-between;
    padding: var(--csp-space-2);
    border-radius: 0.25rem;
    background-color: transparent;
    font-size: var(--csp-font-size-base);
    line-height: 1.5rem;
    text-align: left;
    color: var(--text-title-grey);

    &:hover {
      background-color: var(--background-default-grey-hover);
    }
  }

  .categories__bouton--active {
    background-color: var(--background-default-grey-hover);
    font-weight: var(--csp-font-weight-bold);
  }

  .categories__bouton--archivees {
    margin-top: 1.0625rem;

    &::before {
      content: '';
      position: absolute;
      top: calc(-1 * var(--csp-space-2) - 1px);
      right: 0;
      left: 0;
      height: 1px;
      background-color: var(--border-disabled-grey);
    }
  }

  .categories__total {
    min-width: 1.5rem;
    border-radius: 1rem;
    background-color: var(--background-default-grey-hover);
    font-weight: var(--csp-font-weight-regular);
    text-align: center;
  }
}
</style>
