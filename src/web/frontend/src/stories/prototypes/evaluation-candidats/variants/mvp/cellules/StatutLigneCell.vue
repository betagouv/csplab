<script setup lang="ts">
import type { Offre } from '../store'
import { computed } from 'vue'
import { statutLigne } from '../suivi'

// Statut dans « Hors ligne », en texte simple, sans badge (Alice, 03/12/2026) : « En pause » et depuis quand, ou
// « Publication terminée » (depuis quand : colonne « Fin de publication »).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const s = computed(() => statutLigne(props.row))
</script>

<template>
  <span class="statut">
    <span>{{ s.label }}</span>
    <span
      v-if="s.date"
      class="statut__date"
    >{{ s.date }}</span>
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
