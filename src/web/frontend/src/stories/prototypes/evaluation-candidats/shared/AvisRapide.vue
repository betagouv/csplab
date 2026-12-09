<script setup lang="ts">
// Avis général en un clic (Alice, 09/12/2026), dans la grille et dans la fiche : favorable ou défavorable ; recliquer
// sur l'avis choisi l'efface. Un avis défavorable doit être argumenté : le clic ouvre une fenêtre avec un champ libre,
// l'avis n'est posé qu'une fois l'argumentaire saisi.
import type { Avis } from '../data/evaluations'
import { ref, useId } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { MENTION_CONSULTATION } from '../data/evaluations'

const props = defineProps<{
  legende: string
  candidat: string
  disabled?: boolean
  /** Fiche : libellés à côté des pouces et argumentaire affiché dessous. */
  detaille?: boolean
}>()
const avis = defineModel<Avis | null>({ default: null })
const argumentaire = defineModel<string>('argumentaire', { default: '' })
const nom = useId()

const CHOIX = [
  { value: 'favorable' as const, label: 'Favorable', icone: 'ri:thumb-up-line' },
  { value: 'non_favorable' as const, label: 'Défavorable', icone: 'ri:thumb-down-line' },
]

const dialogue = ref(false)
const saisie = ref('')
function ouvrirArgumentaire() {
  saisie.value = argumentaire.value
  dialogue.value = true
}

function basculer(v: Avis, event: MouseEvent) {
  if (avis.value === v) {
    event.preventDefault()
    avis.value = null
    return
  }
  if (v === 'non_favorable') {
    event.preventDefault()
    ouvrirArgumentaire()
  }
}

function enregistrer() {
  argumentaire.value = saisie.value.trim()
  avis.value = 'non_favorable'
  dialogue.value = false
}

function titre(c: typeof CHOIX[number]): string {
  return !props.detaille && c.value === 'non_favorable' && avis.value === c.value && argumentaire.value
    ? `Défavorable : ${argumentaire.value}`
    : c.label
}
</script>

<template>
  <div
    class="avis-rapide"
    :class="{ 'avis-rapide--detaille': detaille }"
  >
    <fieldset
      class="avis-rapide__groupe"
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
        :title="titre(c)"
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
        <span :class="{ 'sr-only': !detaille }">{{ c.label }}</span>
      </label>
    </fieldset>

    <div
      v-if="detaille && avis === 'non_favorable'"
      class="avis-rapide__argumentaire"
    >
      <p class="avis-rapide__argumentaire-titre">
        Argumentaire
      </p>
      <p
        v-if="argumentaire"
        class="avis-rapide__argumentaire-texte"
      >
        {{ argumentaire }}
      </p>
      <CspButton
        v-if="!disabled"
        :label="argumentaire ? 'Modifier l\'argumentaire' : 'Argumenter l\'avis défavorable'"
        icon="ri:edit-line"
        is-icon-left
        variant="tertiary-no-outline"
        size="sm"
        @click="ouvrirArgumentaire"
      />
    </div>

    <CspDialog
      v-model:open="dialogue"
      title="Argumenter l'avis défavorable"
      :description="`Un avis défavorable doit être argumenté${candidat ? ` (${candidat})` : ''}. ${MENTION_CONSULTATION}`"
    >
      <CspTextarea
        v-model="saisie"
        label="Argumentaire"
        :rows="5"
      />
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="dialogue = false"
        />
        <CspButton
          label="Enregistrer l'avis défavorable"
          :disabled="!saisie.trim()"
          @click="enregistrer"
        />
      </template>
    </CspDialog>
  </div>
</template>

<style scoped lang="scss">
.avis-rapide--detaille {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.avis-rapide__groupe {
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
  gap: 0.375rem;
  min-width: 1.875rem;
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

.avis-rapide--detaille .avis-rapide__choix {
  height: 2rem;
  padding: 0 0.75rem;
  font-size: 0.875rem;
  font-weight: 500;
}

.avis-rapide__groupe:disabled .avis-rapide__choix {
  cursor: default;
  opacity: 0.7;
}

.avis-rapide__argumentaire {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.25rem;
  padding: 0.75rem 1rem;
  border-left: 3px solid var(--border-plain-error);
  background: var(--background-alt-grey);
}

.avis-rapide__argumentaire-titre {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 700;
}

.avis-rapide__argumentaire-texte {
  margin: 0;
  font-size: 0.875rem;
  white-space: pre-line;
}
</style>
