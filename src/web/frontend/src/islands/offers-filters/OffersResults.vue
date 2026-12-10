<script setup lang="ts">
import type { Offer } from './filter'
import { computed, onMounted, onUpdated, useTemplateRef } from 'vue'
import { countLabel } from './filter'

const props = defineProps<{
  offers: Offer[]
  total: number
  page: number
  pageCount: number
  favorites: number[]
  query: string
  bellHref: string
  csrfToken: string
  nextUrl: string
  detailUrl: (id: number) => string
  favoriteUrl: (id: number) => string
}>()

const emit = defineEmits<{
  page: [number]
  favorite: [number]
  rendered: []
}>()

onMounted(() => emit('rendered'))
onUpdated(() => emit('rendered'))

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
  <div class="fr-grid-row fr-grid-row--middle fr-grid-row--gutters fr-mb-3w">
    <div class="fr-col-12 fr-col-md">
      <h2
        ref="heading"
        class="fr-h5 fr-mb-0"
        tabindex="-1"
        data-offers-count
        aria-live="polite"
      >
        {{ countLabel(total) }}
      </h2>
    </div>
    <div class="fr-col-12 fr-col-md-auto">
      <div class="csplab-offers-actions">
        <a
          :key="bellHref"
          class="fr-btn fr-btn--secondary fr-btn--sm fr-icon-notification-3-line fr-btn--icon-left"
          :href="bellHref"
          data-drawer-open
        >Créer une alerte</a>
        <button
          type="button"
          class="fr-btn fr-btn--secondary fr-btn--sm fr-icon-rss-line fr-btn--icon-right"
        >
          Flux RSS
        </button>
      </div>
    </div>
  </div>
  <ul class="fr-grid-row fr-grid-row--gutters csplab-offers-grid">
    <li
      v-for="offer in offers"
      :key="offer.id"
      class="fr-col-12 fr-col-lg-6"
    >
      <div class="fr-card fr-card--no-icon fr-enlarge-link csplab-offer-card">
        <div class="fr-card__body">
          <div class="fr-card__content">
            <h3 class="fr-card__title">
              <a :href="detailUrl(offer.id)">{{ offer.title }}</a>
            </h3>
            <div class="fr-card__desc">
              <p class="fr-card__detail fr-icon-map-pin-2-line">
                {{ offer.place }}
              </p>
              <p class="fr-card__detail fr-icon-user-line">
                {{ offer.employer }}
              </p>
            </div>
            <div class="fr-card__start">
              <ul class="fr-badges-group">
                <li>
                  <p
                    class="fr-badge fr-badge--sm fr-badge--no-icon"
                    :class="[offer.badge]"
                  >
                    {{ offer.versant }}
                  </p>
                </li>
              </ul>
              <ul class="fr-tags-group">
                <li>
                  <p class="fr-tag fr-tag--sm">
                    {{ offer.domain }}
                  </p>
                </li>
              </ul>
            </div>
            <div class="fr-card__end">
              <p class="fr-card__detail fr-icon-calendar-line">
                En ligne depuis le {{ offer.since_label }}
              </p>
            </div>
          </div>
        </div>
        <div class="csplab-offer-card__favorite">
          <form
            method="post"
            :action="favoriteUrl(offer.id)"
            class="fr-m-0"
            data-offer-favorite-form
            @submit.prevent="emit('favorite', offer.id)"
          >
            <input
              type="hidden"
              name="csrfmiddlewaretoken"
              :value="csrfToken"
            >
            <input
              type="hidden"
              name="next"
              :value="nextUrl"
            >
            <button
              type="submit"
              class="fr-btn fr-btn--tertiary-no-outline fr-btn--sm fr-btn--icon-right csplab-offer__favorite"
              :class="isFavorite(offer.id) ? 'fr-icon-star-fill' : 'fr-icon-star-line'"
              :aria-pressed="isFavorite(offer.id) ? 'true' : 'false'"
            >
              {{ isFavorite(offer.id) ? 'Retirer des favoris' : 'Ajouter aux favoris' }}
              <span class="fr-sr-only">: {{ offer.title }}</span>
            </button>
          </form>
        </div>
      </div>
    </li>
  </ul>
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
