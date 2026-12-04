<script setup lang="ts">
import { computed } from 'vue'
import { formatElapsedDays } from '@/utils/date'
import { publicationTerminee } from '../variants/mvp/suivi'
import { offreDe } from './donnees'

// Colonne « Publication » de la liste « Recrutements en cours » : depuis combien de jours, et dessous « Publication
// terminée » quand la date de fin de l'offre est passée (Alice, 04/12/2026).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ value?: unknown, row: { uuid: string } }>()
const terminee = computed(() => {
  const o = offreDe(props.row.uuid)
  return Boolean(o && publicationTerminee(o))
})
</script>

<template>
  <span class="publication">
    <span>{{ value ? formatElapsedDays(String(value)) : '-' }}</span>
    <span
      v-if="terminee"
      class="publication__fin"
    >Publication terminée</span>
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
