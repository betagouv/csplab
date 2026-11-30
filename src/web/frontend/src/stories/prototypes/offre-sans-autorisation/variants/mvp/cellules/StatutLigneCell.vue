<script setup lang="ts">
import type { Offre } from '../store'
import { computed } from 'vue'
import { statutLigne } from '../suivi'

// Statut dans « En ligne » (créée manuellement / téléversée) et « En pause » (en pause depuis) : Alice, 30/11/2026.
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const s = computed(() => statutLigne(props.row))
</script>

<template>
  <span class="statut">
    <span>{{ s.label }}</span>
    <span class="statut__date">{{ s.date }}</span>
  </span>
</template>

<style scoped lang="scss">
.statut {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.statut__date {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
