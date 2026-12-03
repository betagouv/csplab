<script setup lang="ts">
import type { Role } from '../types'
import type { AgentSearchStatus } from '@/features/agents/composables/useFindOrCreateAgent'
import type { AgentRecherche } from '@/features/agents/types'
import AgentAddForm from '@/features/agents/components/AgentAddForm.vue'
import { ROLE_FIELD_LABEL, ROLE_OPTIONS } from '../constants/organisme'

defineProps<{
  status: AgentSearchStatus
  agent?: AgentRecherche | null
  searching?: boolean
  submitting?: boolean
  emailError?: string
}>()

const emit = defineEmits<{
  search: [email: string]
  add: [role: Role]
  reset: []
  cancel: []
}>()
</script>

<template>
  <AgentAddForm
    :status="status"
    :agent="agent"
    :searching="searching"
    :submitting="submitting"
    :email-error="emailError"
    email-label="Courriel"
    :role-label="ROLE_FIELD_LABEL"
    :role-options="ROLE_OPTIONS"
    default-role="agent"
    submit-label="Ajouter l'utilisateur"
    @search="emit('search', $event)"
    @add="emit('add', $event)"
    @reset="emit('reset')"
    @cancel="emit('cancel')"
  />
</template>
