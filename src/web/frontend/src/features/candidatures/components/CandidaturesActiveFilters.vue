<script setup lang="ts">
import type { ActiveFilter } from '../utils/filters'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import CspTooltip from '@/components/base/CspTooltip/CspTooltip.vue'
import { useCandidaturesFilters } from '../composables/useCandidaturesFilters'
import { useFiltersButtonFocus } from '../composables/useCandidaturesToolbar'
import { isFiltering } from '../utils/filters'

defineProps<{
  pending: boolean
  showReset: boolean
}>()

const filters = useCandidaturesFilters()
const { applied, activeFilters } = filters
const focusFiltersButton = useFiltersButtonFocus()

function remove(key: ActiveFilter['key']): void {
  filters.removeFilter(key)
  focusFiltersButton()
}

function reset(): void {
  filters.reset()
  focusFiltersButton()
}
</script>

<template>
  <div
    v-if="pending ? isFiltering(applied) : activeFilters.length > 0"
    class="candidatures-active-filters"
    role="group"
    aria-label="Filtres actifs"
  >
    <CspTooltip
      v-for="filter in activeFilters"
      :key="filter.key"
      :content="filter.fullLabel"
      :disabled="filter.fullLabel === filter.label"
      side="top"
    >
      <CspTag
        variant="dismissible"
        tone="neutral"
        size="sm"
        :label="filter.label"
        :dismiss-label="`${filter.label}, retirer le filtre`"
        @dismiss="remove(filter.key)"
      />
    </CspTooltip>
    <CspButton
      v-if="showReset"
      :class="{ 'candidatures-active-filters__reset--pending': pending }"
      label="Réinitialiser"
      variant="tertiary-no-outline"
      size="sm"
      @click="reset"
    />
  </div>
</template>

<style scoped lang="scss">
.candidatures-active-filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1) var(--csp-space-2);
  margin-bottom: var(--csp-space-3);
}

// The names of the filters come with the candidatures: the hidden button holds their line meanwhile.
.candidatures-active-filters__reset--pending {
  visibility: hidden;
}
</style>
