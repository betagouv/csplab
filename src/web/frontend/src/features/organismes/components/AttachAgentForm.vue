<script setup lang="ts">
import type { AgentRoles, OffreRole, Role } from '../types'
import type { AgentSearchStatus } from '@/features/agents/composables/useFindOrCreateAgent'
import type { AgentRecherche } from '@/features/agents/types'
import { ref } from 'vue'
import AgentAddForm from '@/features/agents/components/AgentAddForm.vue'
import { toAgentRoles } from '../roles'
import OrganismeRolePicker from './OrganismeRolePicker.vue'

const props = defineProps<{
  status: AgentSearchStatus
  agent?: AgentRecherche | null
  searching?: boolean
  submitting?: boolean
  emailError?: string
  role?: Role
}>()

const emit = defineEmits<{
  search: [email: string]
  add: [roles: AgentRoles]
  reset: []
  cancel: []
}>()

const selectedRole = ref<Role>(props.role ?? 'agent')
const selectedOffreRole = ref<OffreRole>('lecteur')
</script>

<template>
  <AgentAddForm
    :status="status"
    :agent="agent"
    :searching="searching"
    :submitting="submitting"
    :email-error="emailError"
    email-label="Courriel"
    submit-label="Ajouter l'utilisateur"
    @search="emit('search', $event)"
    @add="emit('add', toAgentRoles(selectedRole, selectedOffreRole))"
    @reset="emit('reset')"
    @cancel="emit('cancel')"
  >
    <template #fields>
      <OrganismeRolePicker
        v-if="!role"
        v-model:role="selectedRole"
        v-model:offre-role="selectedOffreRole"
      />
    </template>
  </AgentAddForm>
</template>
