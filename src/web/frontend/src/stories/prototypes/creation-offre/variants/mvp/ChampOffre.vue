<script setup lang="ts">
import type { Champ } from './aide'
import type { ControlWidth } from './ChampSimple.vue'
import type { Offre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { alerte, tentatives, useVerrous } from './aide'
import ChampSimple from './ChampSimple.vue'

// A field of the announcement: the common frame, plus the writing alert of `aide.ts` and the « repris de la fiche »
// mention.
const props = defineProps<{
  offre: Offre
  champ: Champ
  label?: string
  hint?: string
  obligatoire?: boolean
  forId?: string
  repris?: boolean
  modifie?: boolean
  /** Champ déterminant pour la demande de validation (organisme avec DAR). */
  requis?: boolean
  /** Champ validé par la DAR : verrouillé. */
  valide?: boolean
  erreur?: string
  compteur?: { texte?: string, max: number }
  controlWidth?: ControlWidth
}>()
const emit = defineEmits<{ restaurer: [] }>()

// Les alertes « à corriger » n'apparaissent qu'après une tentative de publication (retour PO, F6).
const verrous = useVerrous()
const verrouille = computed(() => verrous.value.has(props.label ?? ''))
const a = computed(() => {
  const x = alerte(props.offre, props.champ)
  return x?.niveau === 'attention' && !tentatives.has(props.offre.id) ? null : x
})
</script>

<template>
  <ChampSimple
    :label="label"
    :hint="hint"
    :for-id="forId"
    :obligatoire="obligatoire"
    :erreur="erreur"
    :compteur="compteur"
    :control-width="controlWidth"
    :avertissement="a?.niveau === 'attention' ? a.texte : undefined"
    :info="a && a.niveau !== 'attention' ? a.texte : undefined"
  >
    <template #tete>
      <span
        v-if="requis"
        class="champ__requis"
      >Requis pour la validation</span>
      <span
        v-if="valide"
        class="champ__valide"
      ><CspIcon
        name="ri:lock-line"
        :size="12"
      /> Validé · non modifiable</span>
      <span
        v-if="repris"
        class="champ__tag"
      >Repris de la fiche</span>
      <button
        v-else-if="modifie && !verrouille"
        type="button"
        class="champ__lien"
        @click="emit('restaurer')"
      >
        Reprendre le texte de la fiche
      </button>
    </template>
    <slot />
    <template
      v-if="$slots.message"
      #message
    >
      <slot name="message" />
    </template>
  </ChampSimple>
</template>

<style scoped lang="scss">
.champ__requis {
  margin-left: var(--csp-space-2);
  padding: 0 var(--csp-space-1);
  background: var(--background-alt-blue-france);
  font-size: var(--csp-font-size-xs);
  font-weight: 400;
  color: var(--text-action-high-blue-france);
}

.champ__valide {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  margin-left: var(--csp-space-2);
  font-size: var(--csp-font-size-xs);
  font-weight: 400;
  color: var(--text-mention-grey);
}

.champ__tag {
  margin-left: var(--csp-space-2);
  font-size: var(--csp-font-size-xs);
  font-weight: 400;
  color: var(--text-mention-grey);
}

.champ__lien {
  margin-left: var(--csp-space-2);
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-xs);
  font-weight: 400;
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}
</style>
