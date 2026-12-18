<script setup lang="ts">
import type { Offre } from '../store'
import { computed } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import { decisionValideur, leComplet } from '../store'

defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const result = computed(() => decisionValideur(props.row))
const badge = computed(() => {
  switch (result.value?.decision) {
    case 'accord':
      return { label: 'Autorisé', type: 'success' as const }
    case 'refus':
      return { label: 'Refusé', type: 'error' as const }
    case 'correction':
      return { label: 'Correction demandée', type: 'warning' as const }
    default:
      return { label: 'En attente', type: 'info' as const }
  }
})
</script>

<template>
  <span class="decision-cell">
    <CspBadge
      :label="badge.label"
      :type="badge.type"
      size="sm"
    />
    <span
      v-if="result?.le"
      class="decision-cell__date"
    >{{ leComplet(result.le).replace(/^l/, 'L') }}</span>
  </span>
</template>

<style scoped lang="scss">
.decision-cell {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
}

.decision-cell__date {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
