<script setup lang="ts">
import type { Offre } from '../store'
import { leComplet } from '../store'

// Onglet « À autoriser » : quand la demande a été envoyée, et par qui (Alice, 16/12/2026).
defineOptions({ inheritAttrs: false })
defineProps<{ row: Offre }>()
</script>

<template>
  <span class="demande">
    <span>{{ leComplet(row.validationDemandeeLe).replace(/^l/, 'L') }}</span>
    <span class="demande__par">par {{ row.validationDemandeePar || row.creePar }}</span>
  </span>
</template>

<style scoped lang="scss">
.demande {
  display: flex;
  flex-direction: column;
}

.demande__par {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
