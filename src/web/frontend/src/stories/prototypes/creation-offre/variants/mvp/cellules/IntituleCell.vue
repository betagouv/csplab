<script setup lang="ts">
import type { Offre } from '../store'
import { computed } from 'vue'
import { useNav } from '../nav'

defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const { aller } = useNav()
const lieux = computed(() => props.row.lieu.split(',').map(l => l.trim()).filter(Boolean))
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
      v-if="lieux.length"
      class="intitule__sous"
    >{{ lieux[0] }}{{ lieux.length > 1 ? ` +${lieux.length - 1}` : '' }}</span>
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
