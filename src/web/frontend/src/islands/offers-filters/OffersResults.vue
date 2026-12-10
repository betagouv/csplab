<script setup lang="ts">
import type { Offer } from './filter'
import { computed, useTemplateRef } from 'vue'
import { countLabel } from './filter'

const props = defineProps<{
  offers: Offer[]
  total: number
  page: number
  pageCount: number
  favorites: number[]
  query: string
  detailUrl: (id: number) => string
}>()

const emit = defineEmits<{
  page: [number]
  favorite: [number]
}>()

const heading = useTemplateRef<HTMLElement>('heading')
const pages = computed(() => Array.from({ length: props.pageCount }, (_, index) => index + 1))

function pageHref(number: number): string {
  return `?${props.query}${props.query ? '&' : ''}page=${number}`
}

function goTo(event: MouseEvent, number: number): void {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
    return
  }
  event.preventDefault()
  emit('page', number)
  heading.value?.focus()
}

function isFavorite(id: number): boolean {
  return props.favorites.includes(id)
}
</script>

<template>
  <h2
    ref="heading"
    class="fr-h5 fr-mb-3w"
    tabindex="-1"
    data-offers-count
    aria-live="polite"
  >
    {{ countLabel(total) }}
  </h2>
  <div
    v-for="offer in offers"
    :key="offer.id"
    class="csplab-offer fr-enlarge-link fr-mb-3w"
  >
    <div class="csplab-offer__logo">
      <span>{{ offer.versant }}</span>
    </div>
    <div class="csplab-offer__body">
      <p class="fr-tag fr-tag--sm fr-mb-1w">
        {{ offer.domain }}
      </p>
      <h3 class="fr-h6 fr-mb-1w">
        <a :href="detailUrl(offer.id)">{{ offer.title }}</a>
      </h3>
      <p class="fr-text--xs fr-mb-1v">
        <span
          class="fr-icon-map-pin-2-line fr-icon--sm"
          aria-hidden="true"
        />
        {{ offer.place }}
        &nbsp;&nbsp;
        <span
          class="fr-icon-file-line fr-icon--sm"
          aria-hidden="true"
        />
        {{ offer.versant }}
      </p>
      <p class="fr-text--xs fr-mb-1v">
        <span
          class="fr-icon-user-line fr-icon--sm"
          aria-hidden="true"
        />
        {{ offer.employer }}
      </p>
      <p class="fr-text--xs fr-mb-2w">
        <span
          class="fr-icon-calendar-line fr-icon--sm"
          aria-hidden="true"
        />
        En ligne depuis le {{ offer.since_label }}
      </p>
      <button
        type="button"
        class="fr-btn fr-btn--tertiary-no-outline fr-btn--sm fr-btn--icon-right csplab-offer__favorite"
        :class="isFavorite(offer.id) ? 'fr-icon-star-fill' : 'fr-icon-star-line'"
        :aria-pressed="isFavorite(offer.id) ? 'true' : 'false'"
        @click="emit('favorite', offer.id)"
      >
        {{ isFavorite(offer.id) ? 'Retirer des favoris' : 'Ajouter aux favoris' }}
      </button>
    </div>
  </div>
  <p v-if="offers.length === 0">
    Aucune offre ne correspond à votre recherche.
  </p>
  <nav
    v-if="pageCount > 1"
    role="navigation"
    class="fr-pagination"
    aria-label="Pagination"
  >
    <ul class="fr-pagination__list">
      <li>
        <a
          class="fr-pagination__link fr-pagination__link--prev fr-pagination__link--lg-label"
          :href="page > 1 ? pageHref(page - 1) : undefined"
          :aria-disabled="page > 1 ? undefined : 'true'"
          :role="page > 1 ? undefined : 'link'"
          @click="page > 1 && goTo($event, page - 1)"
        >Page précédente</a>
      </li>
      <li
        v-for="number in pages"
        :key="number"
      >
        <a
          class="fr-pagination__link"
          :href="pageHref(number)"
          :aria-current="number === page ? 'page' : undefined"
          :title="`Page ${number}`"
          @click="goTo($event, number)"
        >{{ number }}</a>
      </li>
      <li>
        <a
          class="fr-pagination__link fr-pagination__link--next fr-pagination__link--lg-label"
          :href="page < pageCount ? pageHref(page + 1) : undefined"
          :aria-disabled="page < pageCount ? undefined : 'true'"
          :role="page < pageCount ? undefined : 'link'"
          @click="page < pageCount && goTo($event, page + 1)"
        >Page suivante</a>
      </li>
    </ul>
  </nav>
</template>
