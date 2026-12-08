<script setup lang="ts">
// Note d'un critère, de 1 à 3, en trois boutons radio compacts (utilisables dans une cellule de tableau). Recliquer sur
// la note choisie l'efface. Manque du design system : CspSegmentedControl n'accepte pas d'absence de valeur (NOTES.md).
import type { Note } from '../data/evaluations'
import { useId } from 'vue'
import { BAREME } from '../data/evaluations'

defineProps<{ legende: string, compact?: boolean, disabled?: boolean }>()
const note = defineModel<Note | undefined>()
const nom = useId()

const NOTES: Note[] = ['1', '2', '3']

function titre(n: Note): string {
  return `${n} — ${BAREME.find(b => b.value === n)!.label}`
}

function basculer(n: Note, event: MouseEvent) {
  if (note.value === n) {
    event.preventDefault()
    note.value = undefined
  }
}
</script>

<template>
  <fieldset
    class="note-critere"
    :class="{ 'note-critere--compact': compact }"
    :disabled="disabled"
  >
    <legend class="sr-only">
      {{ legende }}
    </legend>
    <label
      v-for="n in NOTES"
      :key="n"
      class="note-critere__choix"
      :class="[`note-critere__choix--${n}`, { 'note-critere__choix--actif': note === n }]"
      :title="titre(n)"
    >
      <input
        v-model="note"
        type="radio"
        :name="nom"
        :value="n"
        class="sr-only"
        @click="basculer(n, $event)"
      >
      <span aria-hidden="true">{{ n }}</span>
      <span class="sr-only">{{ titre(n) }}</span>
    </label>
  </fieldset>
</template>

<style scoped lang="scss">
.note-critere {
  display: inline-flex;
  gap: 0.25rem;
  margin: 0;
  padding: 0;
  border: 0;
}

.note-critere__choix {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2rem;
  height: 2rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.25rem;
  background: var(--background-default-grey);
  color: var(--text-mention-grey);
  font-weight: 700;
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:has(input:focus-visible) {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }

  &--actif.note-critere__choix--3 {
    border-color: var(--border-plain-green-emeraude);
    background: var(--background-contrast-green-emeraude);
    color: var(--text-label-green-emeraude);
  }

  &--actif.note-critere__choix--2 {
    border-color: var(--border-plain-yellow-tournesol);
    background: var(--background-contrast-yellow-tournesol);
    color: var(--text-label-yellow-tournesol);
  }

  &--actif.note-critere__choix--1 {
    border-color: var(--border-plain-orange-terre-battue);
    background: var(--background-contrast-orange-terre-battue);
    color: var(--text-label-orange-terre-battue);
  }
}

.note-critere--compact .note-critere__choix {
  width: 1.625rem;
  height: 1.625rem;
  font-size: 0.875rem;
}

.note-critere:disabled .note-critere__choix {
  cursor: default;
  opacity: 0.7;
}
</style>
