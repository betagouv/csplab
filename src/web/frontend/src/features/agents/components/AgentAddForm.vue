<script setup lang="ts">
import type { AgentSearchStatus } from '../composables/useFindOrCreateAgent'
import type { AgentRecherche } from '../types'
import { computed, ref, useId } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawerFooter from '@/components/base/CspDrawer/CspDrawerFooter.vue'
import AgentRechercheForm from './AgentRechercheForm.vue'

const props = defineProps<{
  status: AgentSearchStatus
  agent?: AgentRecherche | null
  searching?: boolean
  submitting?: boolean
  emailError?: string
  emailLabel?: string
  submitLabel: string
}>()

const emit = defineEmits<{
  search: [email: string]
  add: []
  reset: []
  cancel: []
}>()

defineSlots<{
  fields: () => unknown
}>()

const email = ref('')

const isSearched = computed(() => props.status !== 'idle')

const submitButtonLabel = computed(() => props.status === 'not-found' ? 'Créer et ajouter' : props.submitLabel)

function handleSubmit(): void {
  if (isSearched.value) {
    emit('add')
  }
}

const formId = useId()
</script>

<template>
  <form
    :id="formId"
    class="agent-add-form"
    novalidate
    @submit.prevent="handleSubmit"
  >
    <AgentRechercheForm
      v-model="email"
      :label="emailLabel"
      :status="status"
      :agent="agent"
      :searching="searching"
      :error-message="emailError"
      @search="emit('search', $event)"
      @reset="emit('reset')"
    />

    <slot
      v-if="isSearched"
      name="fields"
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
      :label="submitButtonLabel"
      icon="ri:user-add-line"
      is-icon-left
      :disabled="!isSearched || submitting"
    />
  </CspDrawerFooter>
</template>

<style scoped lang="scss">
.agent-add-form {
  display: flex;
  flex-direction: column;
  gap: var(--csp-drawer-body-gap);
}
</style>
