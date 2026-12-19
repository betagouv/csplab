<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterActivite } from '../../data/format'
import { MAINTENANT_SUIVI } from '../../data/suiviMock'
import MessagerieCandidature from '../../shared/suivi/MessagerieCandidature.vue'

// Ordinateur : panneau « Mes conversations » d'après la maquette Figma 183:8739. La liste à gauche,
// le fil de la conversation choisie à droite. `selection` vaut 'nouvelle' pour écrire un nouveau message.
const props = defineProps<{ opportunite: Opportunite }>()
const ouvert = defineModel<boolean>('open', { required: true })
const selection = defineModel<string>('selection', { required: true })

// Annuler un nouveau message revient à la première conversation, ou ferme le panneau s'il n'y en a pas.
function annulerNouvelle() {
  selection.value = props.opportunite.conversations[0]?.id ?? ''
  if (!selection.value) {
    ouvert.value = false
  }
}
</script>

<template>
  <CspDrawer
    v-model:open="ouvert"
    class="panneau"
    size="full"
    title="Mes conversations"
    :description="opportunite.intitule"
  >
    <template #meta>
      <span class="panneau__etiquette">
        <CspIcon
          name="ri:calendar-line"
          :size="12"
        />
        Candidature : {{ opportunite.deposeeLe ? formaterActivite(opportunite.deposeeLe, MAINTENANT_SUIVI) : '' }}
      </span>
      <span class="panneau__etiquette">
        <CspIcon
          name="ri:map-pin-line"
          :size="12"
        />
        {{ opportunite.organisme }}
      </span>
    </template>

    <MessagerieCandidature
      v-model:selection="selection"
      :opportunite="opportunite"
      @annuler-nouvelle="annulerNouvelle"
    />
  </CspDrawer>
</template>

<style scoped lang="scss">
.panneau__etiquette {
  display: inline-flex;
  align-items: center;
  gap: 0.125rem;
  margin-right: var(--csp-space-2);
  padding: 0.125rem var(--csp-space-2);
  border-radius: 0.75rem;
  background: var(--background-contrast-grey);
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-title-grey);
}
</style>
