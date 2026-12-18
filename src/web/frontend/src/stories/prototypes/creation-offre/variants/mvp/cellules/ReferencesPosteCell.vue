<script setup lang="ts">
import type { Offre } from '../store'
import { computed } from 'vue'

defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const filled = computed(() => [props.row.codePoste, props.row.groupeRifseep, props.row.cycleTravail].filter(Boolean).length)
</script>

<template>
  <span
    class="references-cell"
    :class="{ 'references-cell--complete': filled === 3 }"
  >
    {{ filled }} / 3
  </span>
</template>

<style scoped lang="scss">
.references-cell {
  font-variant-numeric: tabular-nums;
  color: var(--text-mention-grey);

  &--complete {
    font-weight: var(--csp-font-weight-medium);
    color: var(--text-default-success);
  }
}
</style>
