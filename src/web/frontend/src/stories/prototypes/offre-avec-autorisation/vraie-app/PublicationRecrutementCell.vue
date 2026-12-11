<script setup lang="ts">
import { computed } from 'vue'
import { formatElapsedDays } from '@/utils/date'
import { offreDe } from './donnees'

// Colonne « Publication » de la liste « Recrutements en cours » : depuis combien de jours, et dessous « Offre hors ligne »
// quand l'offre est en pause ou que sa publication est terminée (Alice, 04/12/2026), comme l'onglet « Hors ligne ».
defineOptions({ inheritAttrs: false })
const props = defineProps<{ value?: unknown, row: { uuid: string } }>()
const horsLigne = computed(() => offreDe(props.row.uuid)?.etat === 'retiree')
</script>

<template>
  <span class="publication">
    <span>{{ value ? formatElapsedDays(String(value)) : '-' }}</span>
    <span
      v-if="horsLigne"
      class="publication__fin"
    >Offre hors ligne</span>
  </span>
</template>

<style scoped lang="scss">
.publication {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.publication__fin {
  white-space: nowrap;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
