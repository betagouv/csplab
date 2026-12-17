<script setup lang="ts">
import type { Membre } from './equipe'
import { onBeforeUnmount } from 'vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import { useRequestOpen } from '@/composables/ui/useRequestOpen'
import { useToast } from '@/composables/ui/useToast'
// eslint-disable-next-line no-restricted-imports -- proto : complète le vrai écran, voir equipe.ts
import { formatAgentLabel } from '@/features/agents/format'
// eslint-disable-next-line no-restricted-imports -- proto : complète le vrai écran, voir equipe.ts
import { useEquipeRecrutement } from '@/features/equipe-recrutement/composables/useEquipeRecrutement'
// eslint-disable-next-line no-restricted-imports -- proto : complète le vrai écran, voir equipe.ts
import EquipeRecrutementView from '@/features/equipe-recrutement/views/EquipeRecrutementView.vue'
import { modification, MODIFIER_ROLE, remplacerMenu } from './equipe'
import ModifierMembre from './ModifierMembre.vue'

// Écran « Équipe » de l'application, avec le rôle et l'étiquette dans un même panneau (ticket betagouv/csplab#1888).
const props = defineProps<{ organismeUuid: string, recrutementUuid: string }>()

onBeforeUnmount(remplacerMenu())
const ouvert = useRequestOpen(modification)
const { changeRole, changingRole, changeTag, changingTag } = useEquipeRecrutement(props.organismeUuid, props.recrutementUuid)
const { addToast } = useToast()

async function enregistrer(role: Membre['recrutement_role'], etiquette: string | null) {
  const membre = modification.requested
  if (!membre) {
    return
  }
  if (role !== membre.recrutement_role) {
    await changeRole({ membre, role })
  }
  await changeTag({ membre, tagUuid: etiquette })
  addToast({ variant: 'success', title: 'Modifications enregistrées', description: `Le rôle et l'étiquette de ${formatAgentLabel(membre)} sont à jour.` })
  ouvert.value = false
}
</script>

<template>
  <EquipeRecrutementView
    :organisme-uuid="organismeUuid"
    :recrutement-uuid="recrutementUuid"
  />
  <CspDrawer
    v-model:open="ouvert"
    :title="MODIFIER_ROLE"
  >
    <ModifierMembre
      v-if="modification.requested"
      :key="modification.requested.uuid"
      :membre="modification.requested"
      :organisme-uuid="organismeUuid"
      :en-cours="changingRole || changingTag"
      @enregistrer="enregistrer"
      @annuler="ouvert = false"
    />
  </CspDrawer>
</template>
