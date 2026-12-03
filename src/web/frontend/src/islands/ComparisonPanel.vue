<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { COMPARISON_LIMIT, matchPercent, removeFromComparison, selection, skillLabels } from './offerSelection'

const panel = ref<HTMLElement | null>(null)

async function remove(offerId: number): Promise<void> {
  removeFromComparison(offerId)
  await nextTick()
  panel.value?.querySelector<HTMLElement>('[data-remove], [data-empty]')?.focus()
}
</script>

<template>
  <div
    id="comparison-body"
    ref="panel"
  >
    <ul
      v-if="selection.compared.length > 0"
      class="fr-grid-row fr-grid-row--gutters csplab-comparison"
    >
      <li
        v-for="offer in selection.compared"
        :key="offer.id"
        class="fr-col-12 fr-col-md-4"
      >
        <div class="csplab-comparison__offer">
          <h3 class="fr-h6 fr-mb-1w">
            {{ offer.title }}
          </h3>
          <p
            v-if="selection.profile.length > 0"
            class="fr-badge fr-badge--sm fr-badge--info fr-badge--no-icon fr-mb-2w"
          >
            Correspondance : {{ matchPercent(selection.profile, offer.skills) }}&nbsp;%
          </p>
          <p class="fr-text--sm fr-mb-1v">
            {{ offer.employer }}
          </p>
          <p class="fr-text--sm fr-mb-2w">
            {{ offer.place }}
          </p>
          <p
            :id="`comparison-skills-${offer.id}`"
            class="fr-text--sm fr-text--bold fr-mb-1w"
          >
            Compétences demandées
          </p>
          <ul
            class="fr-tags-group fr-mb-1w"
            :aria-labelledby="`comparison-skills-${offer.id}`"
          >
            <li
              v-for="slug in offer.skills"
              :key="slug"
            >
              <p
                class="fr-tag fr-tag--sm"
                :class="{ 'fr-icon-check-line fr-tag--icon-left': selection.profile.includes(slug) }"
              >
                {{ skillLabels[slug] ?? slug }}
                <span
                  v-if="selection.profile.includes(slug)"
                  class="fr-sr-only"
                >, dans votre profil</span>
              </p>
            </li>
          </ul>
          <button
            type="button"
            class="fr-btn fr-btn--secondary fr-btn--sm fr-icon-close-line fr-btn--icon-left"
            data-remove
            @click="remove(offer.id)"
          >
            Retirer<span class="fr-sr-only"> : {{ offer.title }}</span>
          </button>
        </div>
      </li>
    </ul>
    <p
      v-else
      tabindex="-1"
      data-empty
    >
      Aucune offre à comparer. Ajoutez jusqu'à {{ COMPARISON_LIMIT }} offres avec le bouton « Comparer » de leur carte.
    </p>
  </div>
</template>
