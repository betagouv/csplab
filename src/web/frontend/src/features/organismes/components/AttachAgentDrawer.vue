<script setup lang="ts">
import type { AgentRoles, Role } from '../types'
import { computed, ref, watch } from 'vue'
import { errorText, hasErrorCode } from '@/api/errors'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import { useToast } from '@/composables/ui/useToast'
import { ORGANISME_ROLE_LABELS } from '@/features/agents/constants/agent'
import { formatAgentLabel } from '@/features/agents/format'
import { useAddAgentToOrganisme } from '../composables/useAddAgentToOrganisme'
import AttachAgentForm from './AttachAgentForm.vue'

const props = defineProps<{
  organismeUuid: string
  role?: Role
}>()

const open = defineModel<boolean>('open', { required: true })

const { status, foundAgent, searching, search, add, submitting, reset } = useAddAgentToOrganisme(
  () => props.organismeUuid,
)
const { addToast } = useToast()

const emailError = ref('')

const title = computed(() => props.role ? `Ajouter un ${ORGANISME_ROLE_LABELS[props.role].toLowerCase()}` : 'Ajouter un utilisateur')

function resetSearch(): void {
  emailError.value = ''
  reset()
}

watch(open, (opened) => {
  if (opened) {
    resetSearch()
  }
})

async function handleAdd(roles: AgentRoles): Promise<void> {
  try {
    const agent = await add(roles)
    addToast({
      variant: 'success',
      title: 'Utilisateur ajouté',
      description: `${formatAgentLabel(agent)} a rejoint l'organisme.`,
    })
    open.value = false
  }
  catch (submitError) {
    if (hasErrorCode(submitError, 'agent_already_attached')) {
      emailError.value = errorText(submitError)
      return
    }
    addToast({ variant: 'error', title: 'L\'ajout de l\'utilisateur a échoué' })
  }
}
</script>

<template>
  <CspDrawer
    v-model:open="open"
    :title="title"
    :size="role ? 'md' : 'xl'"
  >
    <AttachAgentForm
      :status="status"
      :agent="foundAgent"
      :searching="searching"
      :submitting="submitting"
      :email-error="emailError"
      :role="role"
      @search="search"
      @add="handleAdd"
      @reset="resetSearch"
      @cancel="open = false"
    />
  </CspDrawer>
</template>
