<script setup lang="ts">
import type { AuthorizationMark } from './nav'
import { computed, inject, ref } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useVerrous } from './aide'
import { placementSocle } from './etapes'
import { AUTHORIZATION_MARK } from './nav'
import { AUTHORIZATION_FIELDS } from './store'

const props = defineProps<{ label?: string }>()
const authorizationMark = inject(AUTHORIZATION_MARK, ref<AuthorizationMark>('mention'))
const verrous = useVerrous()
const verrouille = computed(() => verrous.value.has(props.label ?? ''))
const visible = computed(() => placementSocle.valeur === 'sur_place' && AUTHORIZATION_FIELDS.some(c => c.label === props.label))
</script>

<template>
  <span
    v-if="verrouille && authorizationMark === 'lock-only'"
    class="socle socle--verrou-discret"
    title="Champ verrouillé par le circuit d'autorisation"
  ><CspIcon
    name="ri:lock-line"
    :size="13"
  /><span class="sr-only">Verrouillé</span></span>
  <span
    v-else-if="verrouille"
    class="socle socle--verrou"
    title="Champ verrouillé par le circuit d'autorisation"
  ><CspIcon
    name="ri:lock-line"
    :size="12"
  /> Verrouillé</span>
  <span
    v-else-if="visible && authorizationMark !== 'none' && authorizationMark !== 'lock-only'"
    class="socle"
    :class="`socle--${authorizationMark}`"
    title="Nécessaire pour demander l'autorisation de recrutement"
  ><CspIcon
    name="ri:shield-check-line"
    :size="authorizationMark === 'badge' ? 12 : 14"
  /><span :class="{ 'sr-only': authorizationMark === 'icon' }">{{ authorizationMark === 'badge' ? 'Pour l\'autorisation' : 'Autorisation' }}</span></span>
</template>

<style scoped lang="scss">
.socle {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  margin-left: var(--csp-space-2);
  font-weight: var(--csp-font-weight-regular);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
  white-space: nowrap;
  vertical-align: middle;

  &--badge {
    padding: 0 var(--csp-space-1);
    background: var(--background-alt-blue-france);
    color: var(--text-action-high-blue-france);
  }

  &--verrou {
    padding: 0 var(--csp-space-1);
    background: var(--background-contrast-grey);
    color: var(--text-mention-grey);
  }

  &--verrou-discret {
    margin-left: var(--csp-space-1);
    color: var(--text-mention-grey);
  }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
</style>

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
