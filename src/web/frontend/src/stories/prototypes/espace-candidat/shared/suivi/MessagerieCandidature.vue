<script setup lang="ts">
import type { Envoi, Opportunite } from '../../data/suiviMock'
import { computed, nextTick, ref, useTemplateRef, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import { ouvrirConversation, repondre } from '../../data/suiviMock'
import ApercuConversation from './ApercuConversation.vue'
import FilMessages from './FilMessages.vue'
import RedactionMessage from './RedactionMessage.vue'

// Messagerie en deux colonnes, comme l'onglet Messages du panneau de candidature de l'ATS :
// les conversations à gauche, la conversation ouverte à droite. Sert au panneau « Mes conversations »
// et à l'onglet Messages de la page en onglets. `selection` vaut 'nouvelle' pour un nouveau message,
// '' quand aucune conversation n'est ouverte.
const props = defineProps<{ opportunite: Opportunite }>()
const emit = defineEmits<{ annulerNouvelle: [] }>()
const selection = defineModel<string>('selection', { required: true })
const conversation = computed(() => props.opportunite.conversations.find(c => c.id === selection.value))
const redaction = ref(false)

const zoneMessages = useTemplateRef('zoneMessages')

// Toujours sur le dernier message : à l'ouverture, en rédigeant, après un envoi (spec « espace candidat »).
watch([conversation, redaction, () => conversation.value?.messages.length], async () => {
  await nextTick()
  zoneMessages.value?.scrollTo({ top: zoneMessages.value.scrollHeight })
}, { flush: 'post', immediate: true })

// Ouvrir une conversation la marque comme lue.
watch(conversation, (c) => {
  redaction.value = false
  if (c) {
    c.nonLue = false
  }
}, { immediate: true })

function envoyer(envoi: Envoi) {
  if (conversation.value) {
    repondre(props.opportunite, conversation.value, envoi)
    redaction.value = false
  }
  else {
    selection.value = ouvrirConversation(props.opportunite, envoi).id
  }
}

function annulerNouvelle() {
  selection.value = ''
  emit('annulerNouvelle')
}
</script>

<template>
  <div class="messagerie">
    <section
      class="messagerie__liste"
      aria-label="Conversations de la candidature"
    >
      <div class="messagerie__liste-entete">
        <h2 class="messagerie__liste-titre">
          Conversations ({{ opportunite.conversations.length }})
        </h2>
        <CspButton
          v-if="opportunite.entretien"
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:mail-add-line"
          aria-label="Nouveau message"
          :aria-pressed="selection === 'nouvelle'"
          @click="selection = 'nouvelle'"
        />
      </div>
      <p
        v-if="!opportunite.conversations.length"
        class="messagerie__aucune"
      >
        Aucune conversation pour le moment
      </p>
      <ApercuConversation
        v-for="c in opportunite.conversations"
        :key="c.id"
        :conversation="c"
        forme="ligne"
        :selectionnee="c.id === selection"
        @ouvrir="selection = c.id"
      />
    </section>

    <section
      class="messagerie__fil"
      aria-label="Fil de discussion"
    >
      <template v-if="conversation">
        <h3 class="messagerie__titre">
          {{ conversation.titre }}
        </h3>
        <div
          ref="zoneMessages"
          class="messagerie__messages"
        >
          <FilMessages :conversation="conversation" />
        </div>
        <div class="messagerie__bas">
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
      <div
        v-else-if="selection === 'nouvelle'"
        class="messagerie__nouvelle"
      >
        <h3 class="messagerie__titre">
          Nouveau message
        </h3>
        <p class="messagerie__aide">
          Votre message sera envoyé à l’équipe qui recrute pour ce poste.
        </p>
        <RedactionMessage
          avec-objet
          @envoyer="envoyer"
          @annuler="annulerNouvelle"
        />
      </div>
      <CspEmptyState
        v-else-if="!opportunite.conversations.length"
        icon="ri:mail-close-line"
        title="Aucune conversation pour le moment"
        description="Vous retrouverez ici les messages échangés avec le recruteur concernant votre candidature."
      >
        <template
          v-if="opportunite.entretien"
          #action
        >
          <CspButton
            variant="secondary"
            icon="ri:mail-add-line"
            is-icon-left
            label="Envoyer un message"
            @click="selection = 'nouvelle'"
          />
        </template>
      </CspEmptyState>
      <CspEmptyState
        v-else
        icon="ri:chat-3-line"
        title="Sélectionnez une conversation"
        description="Choisissez une conversation pour lire les messages échangés avec le recruteur."
      />
    </section>
  </div>
</template>

<style scoped lang="scss">
.messagerie {
  display: grid;
  grid-template-columns: minmax(16rem, 22rem) minmax(0, 1fr);
  height: 100%;
  min-height: 30rem;
  border: 1px solid var(--border-default-grey);
}

.messagerie__liste {
  overflow-y: auto;
  border-right: 1px solid var(--border-default-grey);
}

.messagerie__liste-entete {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--csp-space-2) var(--csp-space-4);
}

.messagerie__liste-titre {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-regular);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

.messagerie__aucune {
  margin: 0;
  padding: 0 var(--csp-space-4);
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-mention-grey);
}

.messagerie__fil {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 0;

  &:has(.messagerie__titre) {
    justify-content: flex-start;
  }
}

.messagerie__titre {
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4) 0;
  font-size: var(--csp-font-size-base);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.messagerie__messages {
  display: flex;
  flex: 1;
  flex-direction: column;
  padding: var(--csp-space-4);
  overflow-y: auto;

  > :first-child {
    margin-top: auto;
  }
}

.messagerie__bas {
  padding: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
}

.messagerie__nouvelle {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: var(--csp-space-3);
  padding-bottom: var(--csp-space-4);

  > :not(h3) {
    margin: 0 var(--csp-space-4);
  }
}

.messagerie__aide {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
