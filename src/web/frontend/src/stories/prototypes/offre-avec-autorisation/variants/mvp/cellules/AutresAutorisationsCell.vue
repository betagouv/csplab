<script setup lang="ts">
import type { Offre } from '../store'
import { compte } from '../store'

// Onglet « À autoriser » : la réponse des autres services du circuit (Alice, 16/12/2026).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const autres = (props.row.validations ?? []).filter(v => !v.valideurs.includes(compte.nom))
</script>

<template>
  <span class="autres">
    <span
      v-for="v in autres"
      :key="v.nom"
    >{{ v.nom }} : {{ v.decision === 'accord' ? 'autorisé' : 'en attente' }}</span>
  </span>
</template>

<style scoped lang="scss">
.autres {
  display: flex;
  flex-direction: column;
}
</style>
