<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { placementSocle } from './etapes'
import { SOCLE } from './store'

// Variante 1 « sur place » (Alice, 11/12/2026) : les champs du socle restent dans leur étape, avec cette mention à
// côté du libellé. Rien en variante 2 : là, toute la première étape est la demande.
const props = defineProps<{ label?: string }>()
const visible = placementSocle.valeur === 'sur_place' && SOCLE.some(c => c.label === props.label)
</script>

<template>
  <span
    v-if="visible"
    class="socle"
    title="Nécessaire pour demander l'autorisation de recrutement"
  ><CspIcon
    name="ri:shield-check-line"
    :size="12"
  /> Pour l'autorisation</span>
</template>

<style scoped lang="scss">
.socle {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  margin-left: var(--csp-space-2);
  padding: 0 var(--csp-space-1);
  background: var(--background-alt-blue-france);
  font-weight: 400;
  font-size: var(--csp-font-size-xs);
  color: var(--text-action-high-blue-france);
  white-space: nowrap;
  vertical-align: middle;
}
</style>
