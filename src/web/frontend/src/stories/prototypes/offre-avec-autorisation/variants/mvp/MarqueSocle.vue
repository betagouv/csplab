<script setup lang="ts">
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useVerrous } from './aide'
import { placementSocle } from './etapes'
import { SOCLE } from './store'

// Variante 1 « sur place » (Alice, 11/12/2026) : les champs du socle restent dans leur étape, avec cette mention à
// côté du libellé. Rien en variante 2 : là, toute la première étape est la demande.
const props = defineProps<{ label?: string }>()
const verrous = useVerrous()
const verrouille = computed(() => verrous.value.has(props.label ?? ''))
const visible = placementSocle.valeur === 'sur_place' && SOCLE.some(c => c.label === props.label)
</script>

<template>
  <span
    v-if="verrouille"
    class="socle socle--verrou"
    title="Les valideurs examinent cette information : elle ne change pas pendant l'attente"
  ><CspIcon
    name="ri:lock-line"
    :size="12"
  /> Verrouillé</span>
  <span
    v-else-if="visible"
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

.socle--verrou {
  background: var(--background-contrast-grey);
  color: var(--text-mention-grey);
}
</style>

<!-- Champ verrouillé : même gris pour tous les types de champ (le kit ne grise que ceux désactivés un par un). -->
<style lang="scss">
.champ__saisie:disabled {
  .csp-select,
  .csp-combobox__anchor,
  .csp-combobox__input {
    border-color: transparent;
    background-color: var(--background-disabled-grey);
    color: var(--text-disabled-grey);
    cursor: not-allowed;
  }

  .csp-radio,
  .csp-radio__label,
  .csp-checkbox__label {
    color: var(--text-disabled-grey);
    cursor: not-allowed;
  }

  .csp-radio__control {
    border-color: var(--border-disabled-grey);
    cursor: not-allowed;
  }

  .csp-radio__indicator {
    background: var(--text-disabled-grey);
  }
}
</style>
