<script setup lang="ts">
import type { Offre } from '../store'
import { computed } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import { statutLigne } from '../suivi'

// Statut dans « Hors ligne » : badge « En pause » ou « Publication terminée », et depuis quand (Alice, 03/12/2026).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const s = computed(() => statutLigne(props.row))
</script>

<template>
  <span class="statut">
    <CspBadge
      :label="s.label"
      :type="s.type"
      size="sm"
    />
    <span class="statut__date">{{ s.date }}</span>
  </span>
</template>

<style scoped lang="scss">
.statut {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
}

.statut__date {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
