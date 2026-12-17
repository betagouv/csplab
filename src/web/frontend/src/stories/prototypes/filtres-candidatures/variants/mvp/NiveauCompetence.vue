<script setup lang="ts">
import { NIVEAUX_COMPETENCE } from './store'

// Niveau attendu d'une compétence, de 1 à 3, facultatif (Alice, 10/12/2026). Un clic sur le niveau choisi le retire.
// Libellés des niveaux à valider.
defineProps<{ competence: string }>()
const niveau = defineModel<number | undefined>()
</script>

<template>
  <span
    class="niveau"
    role="group"
    :aria-label="`Niveau attendu pour « ${competence} »`"
  >
    <span
      class="niveau__label"
      aria-hidden="true"
    >Niveau</span>
    <button
      v-for="n in NIVEAUX_COMPETENCE"
      :key="n.value"
      type="button"
      class="niveau__choix"
      :class="{ 'niveau__choix--actif': niveau === n.value }"
      :aria-pressed="niveau === n.value"
      :title="`${n.value} · ${n.label}`"
      :aria-label="`${n.value} · ${n.label}`"
      @click="niveau = niveau === n.value ? undefined : n.value"
    >
      {{ n.value }}
    </button>
  </span>
</template>

<style scoped lang="scss">
.niveau {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  gap: 2px;
}

.niveau__label {
  margin-right: var(--csp-space-1);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.niveau__choix {
  display: inline-grid;
  place-items: center;
  width: 1.5rem;
  height: 1.5rem;
  padding: 0;
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
  font: inherit;
  font-size: var(--csp-font-size-xs);
  color: var(--text-default-grey);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }

  &--actif {
    border-color: var(--border-action-high-blue-france);
    background: var(--background-action-high-blue-france);
    font-weight: 700;
    color: var(--text-inverted-blue-france);

    &:hover {
      background: var(--background-action-high-blue-france-hover);
    }
  }
}
</style>
