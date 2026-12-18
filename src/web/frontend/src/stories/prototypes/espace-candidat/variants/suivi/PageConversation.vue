<script setup lang="ts">
import type { Envoi, Opportunite } from '../../data/suiviMock'
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterDateLongue } from '../../data/format'
import { ouvrirConversation, repondre } from '../../data/suiviMock'
import FilMessages from '../../shared/suivi/FilMessages.vue'
import RedactionMessage from '../../shared/suivi/RedactionMessage.vue'

// Téléphone : une conversation en pleine page, d'après la maquette Figma 102:2506. Avec
// `conversationId` = 'nouvelle', la page sert à écrire un nouveau message.
const props = defineProps<{ opportunite: Opportunite, conversationId: string }>()
const emit = defineEmits<{ retour: [], ouverte: [id: string] }>()

const conversation = computed(() => props.opportunite.conversations.find(c => c.id === props.conversationId))
const redaction = ref(false)

watch(redaction, async () => {
  await nextTick()
  window.scrollTo({ top: document.body.scrollHeight })
})

watch(conversation, (c) => {
  if (c) {
    c.nonLue = false
  }
}, { immediate: true })

// Arrivée sur le dernier message, comme le demande la spec.
onMounted(async () => {
  await nextTick()
  window.scrollTo({ top: document.body.scrollHeight })
})

async function envoyer(envoi: Envoi) {
  if (conversation.value) {
    repondre(props.opportunite, conversation.value, envoi)
    redaction.value = false
  }
  else {
    emit('ouverte', ouvrirConversation(props.opportunite, envoi).id)
  }
  await nextTick()
  window.scrollTo({ top: document.body.scrollHeight })
}
</script>

<template>
  <div
    class="page-conv"
    :class="{ 'page-conv--redaction': redaction }"
  >
    <button
      type="button"
      class="page-conv__retour"
      @click="emit('retour')"
    >
      <CspIcon
        name="ri:arrow-left-line"
        :size="16"
      />
      Retour à la candidature
    </button>

    <template v-if="conversation">
      <h1 class="page-conv__titre">
        {{ conversation.titre }}
        <span class="page-conv__offre">{{ opportunite.intitule }}</span>
      </h1>
      <span class="page-conv__etiquette">
        <CspIcon
          name="ri:calendar-line"
          :size="12"
        />
        Créée le {{ formaterDateLongue(conversation.creeeLe) }}
      </span>
      <h2 class="page-conv__sous-titre">
        Messages
      </h2>
      <FilMessages :conversation="conversation" />
      <div class="page-conv__bas">
        <RedactionMessage
          v-if="redaction"
          @envoyer="envoyer"
          @annuler="redaction = false"
        />
        <CspButton
          v-else
          variant="secondary"
          icon="ri:mail-add-line"
          is-icon-left
          label="Envoyer un message"
          @click="redaction = true"
        />
      </div>
    </template>

    <template v-else>
      <h1 class="page-conv__titre">
        Nouveau message
        <span class="page-conv__offre">{{ opportunite.intitule }}</span>
      </h1>
      <p class="page-conv__aide">
        Votre message sera envoyé à l’équipe qui recrute pour ce poste.
      </p>
      <RedactionMessage
        avec-objet
        @envoyer="envoyer"
        @annuler="emit('retour')"
      />
    </template>
  </div>
</template>

<style scoped lang="scss">
.page-conv {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  // Place pour la barre « Envoyer un message » fixée en bas.
  padding-bottom: 6rem;
}

.page-conv--redaction {
  padding-bottom: 20rem;
}

.page-conv__retour {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  align-self: flex-start;
  padding: var(--csp-space-1) 0;
  border: none;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.page-conv__titre {
  display: flex;
  flex-direction: column;
  margin: 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.page-conv__offre {
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-regular);
  line-height: 1.75rem;
  color: var(--text-mention-grey);
}

.page-conv__etiquette {
  display: inline-flex;
  align-items: center;
  gap: 0.125rem;
  align-self: flex-start;
  margin-top: calc(-1 * var(--csp-space-2));
  padding: 0.125rem var(--csp-space-2);
  border-radius: 0.75rem;
  background: var(--background-contrast-grey);
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
}

.page-conv__sous-titre {
  margin: var(--csp-space-2) 0 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.page-conv__aide {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

// Zone de réponse fixée en bas de l'écran (spec « espace candidat »).
.page-conv__bas {
  position: fixed;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: var(--csp-z-sticky);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);

  > * {
    width: 100%;
  }

  > :deep(.csp-button) {
    width: auto;
  }
}
</style>
