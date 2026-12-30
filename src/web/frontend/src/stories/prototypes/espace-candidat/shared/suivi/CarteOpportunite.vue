<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import { computed, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterActivite } from '../../data/format'
import { badgeCandidature, MAINTENANT_SUIVI, nbNonLues } from '../../data/suiviMock'

const props = defineProps<{
  opportunite: Opportunite
}>()

// Deux zones de clic (Alice, 21/12/2026) : le haut ouvre le panneau sur l'onglet Offre,
// « N conversations non lues » l'ouvre sur l'onglet Messages.
const emit = defineEmits<{ ouvrir: [onglet: 'offre' | 'messages'] }>()
const statut = computed(() => {
  const o = props.opportunite
  return o.statut === 'sauvegardee' ? null : badgeCandidature({ ...o, statut: o.statut })
})
const nonLues = computed(() => nbNonLues(props.opportunite))
const sauvegardee = ref(true)
const quand = computed(() => formaterActivite(props.opportunite.derniereActivite, MAINTENANT_SUIVI))
</script>

<template>
  <div
    v-if="!statut"
    class="carte carte--offre"
  >
    <div class="carte__textes">
      <span class="carte__intitule">{{ opportunite.intitule }}</span>
      <span class="carte__organisme">{{ opportunite.organisme }}</span>
      <span class="carte__date">Sauvegardée : {{ quand }}</span>
    </div>
    <div class="carte__actions">
      <CspButton
        variant="tertiary"
        :icon="sauvegardee ? 'ri:star-fill' : 'ri:star-line'"
        :aria-label="`Offre sauvegardée : ${opportunite.intitule}`"
        :aria-pressed="sauvegardee"
        size="sm"
        @click="sauvegardee = !sauvegardee"
      />
      <CspButton
        label="Postuler"
        size="sm"
      />
    </div>
  </div>

  <div
    v-else
    class="carte carte--candidature"
  >
    <button
      type="button"
      class="carte__zone carte__principal"
      @click="emit('ouvrir', 'offre')"
    >
      <span class="carte__textes">
        <span class="carte__organisme">{{ opportunite.organisme }}</span>
        <span class="carte__intitule">{{ opportunite.intitule }}</span>
        <span class="carte__statut">
          <CspBadge
            :label="statut.label"
            :type="statut.ton"
            :with-icon="false"
          />
          <span
            v-if="opportunite.canal"
            class="carte__date"
          >Envoyée : {{ quand }}</span>
          <span
            v-else
            class="carte__date"
          ><span class="sr-only">Dernière activité : </span>{{ quand }}</span>
        </span>
      </span>
      <CspIcon
        name="ri:arrow-right-s-line"
        :size="20"
        class="carte__chevron"
      />
    </button>
    <button
      v-if="nonLues > 0"
      type="button"
      class="carte__zone carte__messages"
      @click="emit('ouvrir', 'messages')"
    >
      <CspIcon
        name="ri:mail-unread-fill"
        :size="12"
      />
      {{ nonLues }} {{ nonLues > 1 ? 'conversations non lues' : 'conversation non lue' }}
    </button>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.carte {
  width: 100%;
  padding: var(--csp-space-4) var(--csp-space-3);
  border: 1px solid var(--border-disabled-grey);
  border-radius: var(--csp-raised-radius);
  background-color: var(--background-default-grey);
  font: inherit;
  text-align: left;
  color: var(--text-title-grey);
}

.carte--offre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
}

.carte--candidature {
  display: flex;
  flex-direction: column;
  padding: 0;
  overflow: hidden;
}

.carte__zone {
  border: none;
  background: none;
  font: inherit;
  text-align: left;
  color: inherit;
  cursor: pointer;

  &:hover {
    background-color: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: calc(-1 * var(--csp-focus-ring-offset) - 2px);
  }
}

.carte__principal {
  display: flex;
  align-items: center;
  width: 100%;
  padding: var(--csp-space-4) var(--csp-space-3);
}

.carte__textes {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.5rem;
}

.carte__intitule {
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-bold);
}

.carte__organisme {
  font-size: var(--csp-font-size-base);
}

.carte__statut {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1) var(--csp-space-3);
  margin: var(--csp-space-3) 0 0;
}

// Téléphone, « mobile first » (Alice, 30/12/2026) : intitulé d'abord, employeur dessous, état
// et date sur une ligne, pas de flèche (toute la carte s'ouvre), conversations non lues dans la
// carte, sans bande séparée.
@include bp.below(bp.$md) {
  .carte__principal .carte__intitule {
    order: -1;
  }

  .carte__principal .carte__organisme {
    color: var(--text-mention-grey);
  }

  .carte__statut {
    margin-top: var(--csp-space-2);
  }

  .carte__chevron {
    display: none;
  }

  .carte--candidature .carte__messages {
    padding: 0 var(--csp-space-3) var(--csp-space-4);
    border-top: none;
    margin-top: calc(-1 * var(--csp-space-2));
  }
}

.carte__date {
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-mention-grey);
}

.carte__actions {
  display: flex;
  align-items: stretch;
  gap: var(--csp-space-2);
}

.carte__chevron {
  flex-shrink: 0;
  color: var(--text-action-high-blue-france);
}

.carte__messages {
  display: flex;
  align-items: center;
  gap: var(--csp-space-1);
  width: 100%;
  padding: var(--csp-space-2) var(--csp-space-3);
  border-top: 1px solid var(--border-disabled-grey);
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--background-action-high-blue-france-active);
}
</style>
