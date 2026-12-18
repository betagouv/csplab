<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import { computed, nextTick, ref } from 'vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { opportunites, reinitialiserSuivi } from '../../data/suiviMock'
import EnTeteCandidat from '../../shared/suivi/EnTeteCandidat.vue'
import MenuBasMobile from '../../shared/suivi/MenuBasMobile.vue'
import DetailCandidature from './DetailCandidature.vue'
import PageConversation from './PageConversation.vue'
import PanneauConversations from './PanneauConversations.vue'
import SuiviCandidatures from './SuiviCandidatures.vue'

// Parcours du suivi : liste → candidature → conversations. Sur ordinateur, les conversations
// s'ouvrent dans un panneau par-dessus la candidature ; sur téléphone, en pleine page.
const props = defineProps<{
  candidature?: string
  // Identifiant d'une conversation, ou 'nouvelle' pour écrire un nouveau message.
  conversation?: string
}>()

reinitialiserSuivi()

const ordinateur = useMediaQuery('(width >= 48em)')

const candidatureId = ref(props.candidature ?? '')
const conversationId = ref(props.conversation ?? '')
const opportunite = computed(() => opportunites.find(o => o.id === candidatureId.value) as
  (Opportunite & { statut: Exclude<Opportunite['statut'], 'sauvegardee'> }) | undefined)

const panneauOuvert = computed({
  get: () => ordinateur.value && Boolean(opportunite.value && conversationId.value),
  set: (ouvert) => {
    if (!ouvert) {
      conversationId.value = ''
    }
  },
})
const pageConversation = computed(() => !ordinateur.value && Boolean(opportunite.value && conversationId.value))

async function aller(candidature: string, conversation = '') {
  candidatureId.value = candidature
  conversationId.value = conversation
  await nextTick()
  window.scrollTo({ top: 0 })
}
</script>

<template>
  <div class="espace">
    <EnTeteCandidat />

    <main class="espace__contenu">
      <PageConversation
        v-if="opportunite && pageConversation"
        :key="conversationId"
        :opportunite="opportunite"
        :conversation-id="conversationId"
        @retour="aller(candidatureId)"
        @ouverte="id => conversationId = id"
      />
      <DetailCandidature
        v-else-if="opportunite"
        :opportunite="opportunite"
        @retour="aller('')"
        @ouvrir-conversation="id => conversationId = id"
        @nouvelle-conversation="conversationId = 'nouvelle'"
      />
      <SuiviCandidatures
        v-else
        @ouvrir="id => aller(id)"
      />
    </main>

    <MenuBasMobile v-if="!pageConversation" />

    <PanneauConversations
      v-if="opportunite"
      v-model:open="panneauOuvert"
      v-model:selection="conversationId"
      :opportunite="opportunite"
    />
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.espace {
  min-height: 100vh;
  background-color: var(--background-default-grey);
}

.espace__contenu {
  // Le bas laisse la dernière carte défiler au-dessus du menu flottant.
  padding: var(--csp-space-4) var(--csp-space-4) 7rem;
}

@include bp.from(bp.$md) {
  .espace__contenu {
    max-width: 79rem;
    margin: 0 auto;
    padding: var(--csp-space-6) var(--csp-space-8) var(--csp-space-12);
  }
}
</style>
