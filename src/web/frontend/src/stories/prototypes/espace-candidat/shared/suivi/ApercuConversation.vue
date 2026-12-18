<script setup lang="ts">
import type { Conversation } from '../../data/suiviMock'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterDateHeure } from '../../data/format'
import { MAINTENANT_SUIVI } from '../../data/suiviMock'

// « carte » : bloc bordé de la page d'une candidature. « ligne » : liste du panneau des conversations.
const props = withDefaults(defineProps<{
  conversation: Conversation
  forme?: 'carte' | 'ligne'
  selectionnee?: boolean
}>(), {
  forme: 'carte',
  selectionnee: false,
})

const emit = defineEmits<{ ouvrir: [] }>()

const dernier = computed(() => props.conversation.messages.at(-1))
const apercu = computed(() => dernier.value?.texte.replace(/\s+/g, ' ') ?? '')
</script>

<template>
  <button
    type="button"
    class="apercu"
    :class="[`apercu--${forme}`, { 'apercu--non-lue': conversation.nonLue, 'apercu--selectionnee': selectionnee }]"
    :aria-current="selectionnee ? 'true' : undefined"
    @click="emit('ouvrir')"
  >
    <span class="apercu__textes">
      <span class="apercu__titre">{{ conversation.titre }}</span>
      <span class="apercu__dernier">
        <span
          v-if="conversation.nonLue && forme === 'ligne'"
          class="apercu__point"
          aria-hidden="true"
        />
        <span class="apercu__texte">{{ apercu }}</span>
      </span>
      <span
        v-if="dernier"
        class="apercu__meta"
      >{{ dernier.auteur }} • {{ formaterDateHeure(dernier.envoyeLe, MAINTENANT_SUIVI) }}</span>
    </span>
    <span
      v-if="forme === 'carte'"
      class="apercu__droite"
    >
      <span
        v-if="conversation.nonLue"
        class="apercu__non-lue"
      >
        <CspIcon
          name="ri:mail-unread-fill"
          :size="12"
        />
        <span class="apercu__non-lue-texte">Non lue</span>
      </span>
      <CspIcon
        name="ri:arrow-right-s-line"
        :size="20"
        class="apercu__chevron"
      />
    </span>
    <span
      v-else-if="conversation.nonLue"
      class="sr-only"
    >Non lue</span>
  </button>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.apercu {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  width: 100%;
  padding: var(--csp-space-2) var(--csp-space-3) var(--csp-space-2) var(--csp-space-4);
  border: 1px solid var(--border-disabled-grey);
  border-radius: var(--csp-raised-radius);
  background: var(--background-default-grey);
  font: inherit;
  text-align: left;
  color: var(--text-title-grey);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: calc(-1 * var(--csp-focus-ring-width));
  }
}

.apercu--carte.apercu--non-lue {
  border-left: 4px solid var(--background-action-high-blue-france-hover);
  padding-left: calc(var(--csp-space-4) - 3px);
}

.apercu--ligne {
  padding: var(--csp-space-3) var(--csp-space-4);
  border: none;
  border-bottom: 1px solid var(--border-default-grey);
  border-radius: 0;
}

.apercu--selectionnee {
  border-left: 4px solid var(--border-action-high-blue-france);
  padding-left: calc(var(--csp-space-4) - 4px);
  background: var(--background-alt-blue-france);
}

.apercu__textes {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: var(--csp-space-2);
  min-width: 0;
}

.apercu__titre {
  font-size: var(--csp-font-size-base);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
}

.apercu__dernier {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  min-width: 0;
}

.apercu__texte {
  overflow: hidden;
  font-size: var(--csp-font-size-sm);
  line-height: 1.5rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.apercu--ligne.apercu--non-lue .apercu__texte {
  font-size: var(--csp-font-size-xs);
  color: var(--background-action-high-blue-france-active);
}

.apercu__point {
  flex-shrink: 0;
  width: 0.625rem;
  height: 0.625rem;
  border-radius: 50%;
  background: var(--background-action-high-blue-france-active);
}

.apercu__meta {
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
}

.apercu__droite {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: var(--csp-space-2);
}

.apercu__non-lue {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-medium);
  color: var(--background-action-high-blue-france-active);
}

.apercu__chevron {
  color: var(--text-action-high-blue-france);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

// Téléphone : seule l'icône dit « non lue », comme dans la maquette.
@include bp.below(bp.$md) {
  .apercu__non-lue-texte {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }
}
</style>
