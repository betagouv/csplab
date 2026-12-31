<script setup lang="ts">
import type { AgentOrganisme, AgentRoles, OffreRole, Role } from '../types'
import { computed, ref, useId } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawerFooter from '@/components/base/CspDrawer/CspDrawerFooter.vue'
import AgentEmail from '@/features/agents/components/AgentEmail.vue'
import { toAgentRoles } from '../roles'
import OrganismeRolePicker from './OrganismeRolePicker.vue'

const props = defineProps<{
  agent: AgentOrganisme
  submitting?: boolean
}>()

const emit = defineEmits<{
  submit: [roles: AgentRoles]
  cancel: []
}>()

const formId = useId()
const selectedRole = ref<Role>(props.agent.role)
const selectedOffreRole = ref<OffreRole>(props.agent.offre_role)

const changed = computed(() =>
  selectedRole.value !== props.agent.role
  || (selectedRole.value === 'agent' && selectedOffreRole.value !== props.agent.offre_role),
)
</script>

<template>
  <form
    :id="formId"
    class="organisme-role-form"
    novalidate
    @submit.prevent="emit('submit', toAgentRoles(selectedRole, selectedOffreRole))"
  >
    <AgentEmail :email="agent.email" />

    <OrganismeRolePicker
      v-model:role="selectedRole"
      v-model:offre-role="selectedOffreRole"
    />
  </form>

  <CspDrawerFooter>
    <CspButton
      variant="secondary"
      type="button"
      label="Annuler"
      @click="emit('cancel')"
    />
    <CspButton
      type="submit"
      :form="formId"
      label="Enregistrer les modifications"
      icon="ri:save-3-line"
      is-icon-left
      :disabled="!changed || submitting"
    />
  </CspDrawerFooter>
</template>

<style scoped lang="scss">
.organisme-role-form {
  display: flex;
  flex-direction: column;
  gap: var(--csp-drawer-body-gap);
}
</style>
