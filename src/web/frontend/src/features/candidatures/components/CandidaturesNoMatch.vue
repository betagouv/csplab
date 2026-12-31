<script setup lang="ts">
import CspButton from '@/components/base/CspButton/CspButton.vue'
import { useCandidaturesFilters } from '../composables/useCandidaturesFilters'
import { useFiltersButtonFocus } from '../composables/useCandidaturesToolbar'
import { NO_MATCH_LABEL } from '../constants/candidature'

const filters = useCandidaturesFilters()
const focusFiltersButton = useFiltersButtonFocus()

function reset(): void {
  filters.reset()
  focusFiltersButton()
}
</script>

<template>
  <div class="candidatures-no-match">
    <p class="candidatures-no-match__label">
      {{ NO_MATCH_LABEL }}
    </p>
    <CspButton
      label="Réinitialiser les filtres"
      variant="tertiary-no-outline"
      size="sm"
      icon="ri:refresh-line"
      is-icon-left
      @click="reset"
    />
  </div>
</template>

<style scoped lang="scss">
.candidatures-no-match {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
}

.candidatures-no-match__label {
  margin: 0;
  font-size: var(--csp-font-size-sm);
}
</style>
