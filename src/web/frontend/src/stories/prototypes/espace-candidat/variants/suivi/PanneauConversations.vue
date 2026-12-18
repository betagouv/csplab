<script setup lang="ts">
import type { Envoi, Opportunite } from '../../data/suiviMock'
import { computed, nextTick, ref, useTemplateRef, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterActivite } from '../../data/format'
import { MAINTENANT_SUIVI, ouvrirConversation, repondre } from '../../data/suiviMock'
import ApercuConversation from '../../shared/suivi/ApercuConversation.vue'
import FilMessages from '../../shared/suivi/FilMessages.vue'
import RedactionMessage from '../../shared/suivi/RedactionMessage.vue'

// Ordinateur : panneau « Mes conversations » d'après la maquette Figma 183:8739. La liste à gauche,
// le fil de la conversation choisie à droite. `selection` vaut 'nouvelle' pour écrire un nouveau message.
const props = defineProps<{ opportunite: Opportunite }>()
const ouvert = defineModel<boolean>('open', { required: true })
const selection = defineModel<string>('selection', { required: true })

const conversation = computed(() => props.opportunite.conversations.find(c => c.id === selection.value))
const redaction = ref(false)

const zoneMessages = useTemplateRef('zoneMessages')

// Toujours sur le dernier message : à l'ouverture, en rédigeant, après un envoi (spec « espace candidat »).
watch([conversation, redaction, () => conversation.value?.messages.length, ouvert], async () => {
  await nextTick()
  zoneMessages.value?.scrollTo({ top: zoneMessages.value.scrollHeight })
}, { flush: 'post' })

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

    <div class="panneau__boite">
      <div class="panneau__liste">
        <div class="panneau__liste-entete">
          <span>Conversations ({{ opportunite.conversations.length }})</span>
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
        <ApercuConversation
          v-for="c in opportunite.conversations"
          :key="c.id"
          :conversation="c"
          forme="ligne"
          :selectionnee="c.id === selection"
          @ouvrir="selection = c.id"
        />
      </div>

      <div class="panneau__fil">
        <template v-if="conversation">
          <h3 class="panneau__titre-conversation">
            {{ conversation.titre }}
          </h3>
          <div
            ref="zoneMessages"
            class="panneau__messages"
          >
            <FilMessages :conversation="conversation" />
          </div>
          <div class="panneau__bas">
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
          v-else
          class="panneau__nouvelle"
        >
          <h3 class="panneau__titre-conversation">
            Nouveau message
          </h3>
          <p class="panneau__aide">
            Votre message sera envoyé à l’équipe qui recrute pour ce poste.
          </p>
          <RedactionMessage
            avec-objet
            @envoyer="envoyer"
            @annuler="annulerNouvelle"
          />
        </div>
      </div>
    </div>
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

.panneau__boite {
  display: grid;
  grid-template-columns: minmax(16rem, 1fr) minmax(0, 40rem);
  height: 100%;
  min-height: 30rem;
  border: 1px solid var(--border-disabled-grey);
}

.panneau__liste {
  overflow-y: auto;
  border-right: 1px solid var(--border-default-grey);
}

.panneau__liste-entete {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--csp-space-2) var(--csp-space-4);
  font-size: var(--csp-font-size-sm);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

.panneau__fil {
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.panneau__titre-conversation {
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4) 0;
  font-size: var(--csp-font-size-base);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.panneau__messages {
  display: flex;
  flex: 1;
  flex-direction: column;
  overflow-y: auto;

  > :first-child {
    margin-top: auto;
  }
  padding: var(--csp-space-4);
}

.panneau__bas {
  padding: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
}

.panneau__nouvelle {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  padding-bottom: var(--csp-space-4);

  > :not(h3) {
    margin: 0 var(--csp-space-4);
  }
}

.panneau__aide {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
