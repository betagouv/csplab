<script setup lang="ts">
// Avis d'entretien en un clic, dans une cellule de la grille (Alice, 09/12/2026), comme les notes : favorable ou
// défavorable ; recliquer sur l'avis choisi l'efface.
import type { Avis } from '../data/evaluations'
import { useId } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

defineProps<{ legende: string, disabled?: boolean }>()
const avis = defineModel<Avis | null>({ default: null })
const nom = useId()

const CHOIX = [
  { value: 'favorable' as const, label: 'Favorable', icone: 'ri:thumb-up-line' },
  { value: 'non_favorable' as const, label: 'Défavorable', icone: 'ri:thumb-down-line' },
]

function basculer(v: Avis, event: MouseEvent) {
  if (avis.value === v) {
    event.preventDefault()
    avis.value = null
  }
}
</script>

<template>
  <fieldset
    class="avis-rapide"
    :disabled="disabled"
  >
    <legend class="sr-only">
      {{ legende }}
    </legend>
    <label
      v-for="c in CHOIX"
      :key="c.value"
      class="avis-rapide__choix"
      :class="[`avis-rapide__choix--${c.value}`, { 'avis-rapide__choix--actif': avis === c.value }]"
      :title="c.label"
    >
      <input
        v-model="avis"
        type="radio"
        :name="nom"
        :value="c.value"
        class="sr-only"
        @click="basculer(c.value, $event)"
      >
      <CspIcon
        :name="c.icone"
        :size="16"
        aria-hidden="true"
      />
      <span class="sr-only">{{ c.label }}</span>
    </label>
  </fieldset>
</template>

<style scoped lang="scss">
.avis-rapide {
  display: inline-flex;
  gap: 0.25rem;
  margin: 0;
  padding: 0;
  border: 0;
}

.avis-rapide__choix {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 1.875rem;
  height: 1.625rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.25rem;
  background: var(--background-default-grey);
  color: var(--text-mention-grey);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:has(input:focus-visible) {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }

  &--actif.avis-rapide__choix--favorable {
    border-color: var(--border-plain-success);
    background: var(--background-contrast-success);
    color: var(--text-default-success);
  }

  &--actif.avis-rapide__choix--non_favorable {
    border-color: var(--border-plain-error);
    background: var(--background-contrast-error);
    color: var(--text-default-error);
  }
}

.avis-rapide:disabled .avis-rapide__choix {
  cursor: default;
  opacity: 0.7;
}
</style>
