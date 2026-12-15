<script setup lang="ts">
import type { Offre } from '../store'
import { useNav } from '../nav'

// Intitulé, puis le lieu. Nom du service retiré : information pas encore disponible (Alice, 15/12/2026). La référence a sa
// propre colonne (retours tests, 09/12/2026).
defineOptions({ inheritAttrs: false })
defineProps<{ row: Offre }>()
const { aller } = useNav()
</script>

<template>
  <div class="intitule">
    <button
      type="button"
      class="intitule__titre"
      @click="aller({ nom: 'offre', id: row.id })"
    >
      {{ row.titre || 'Sans titre' }}
    </button>
    <span
      v-if="row.lieu"
      class="intitule__sous"
    >{{ row.lieu }}</span>
  </div>
</template>

<style scoped lang="scss">
.intitule {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.intitule__titre {
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-weight: 600;
  color: var(--text-title-grey);
  text-align: left;
  cursor: pointer;

  &:hover {
    text-decoration: underline;
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.intitule__sous {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
