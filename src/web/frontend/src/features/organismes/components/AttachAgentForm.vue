<script setup lang="ts">
import type { Role } from '../types'
import type { AgentSearchStatus } from '@/features/agents/composables/useFindOrCreateAgent'
import type { AgentRecherche } from '@/features/agents/types'
import { ref } from 'vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import AgentAddForm from '@/features/agents/components/AgentAddForm.vue'
import { ROLE_FIELD_LABEL, ROLE_OPTIONS } from '../constants/organisme'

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
  add: [role: Role]
  reset: []
  cancel: []
}>()

const selectedRole = ref<Role>(props.role ?? 'agent')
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
    @add="emit('add', selectedRole)"
    @reset="emit('reset')"
    @cancel="emit('cancel')"
  >
    <template #fields>
      <CspRadioGroup
        v-if="!role"
        v-model="selectedRole"
        :label="ROLE_FIELD_LABEL"
        name="role"
        :options="ROLE_OPTIONS"
      />
    </template>
  </AgentAddForm>
</template>
