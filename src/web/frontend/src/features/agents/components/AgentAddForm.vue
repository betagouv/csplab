<script setup lang="ts" generic="R extends string">
import type { AgentSearchStatus } from '../composables/useFindOrCreateAgent'
import type { AgentRecherche } from '../types'
import type { CspRadioGroupOption } from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import { computed, ref, shallowRef, useId } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawerFooter from '@/components/base/CspDrawer/CspDrawerFooter.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import AgentRechercheForm from './AgentRechercheForm.vue'

const props = defineProps<{
  status: AgentSearchStatus
  agent?: AgentRecherche | null
  searching?: boolean
  submitting?: boolean
  emailError?: string
  emailLabel?: string
  roleLabel: string
  roleOptions: CspRadioGroupOption<R>[]
  defaultRole: R
  submitLabel: string
}>()

const emit = defineEmits<{
  search: [email: string]
  add: [role: R]
  reset: []
  cancel: []
}>()

defineSlots<{
  fields?: () => unknown
}>()

const email = ref('')
const role = shallowRef<R>(props.defaultRole)

const isSearched = computed(() => props.status !== 'idle')

const submitButtonLabel = computed(() => props.status === 'not-found' ? 'Créer et ajouter' : props.submitLabel)

function handleSubmit(): void {
  if (isSearched.value) {
    emit('add', role.value)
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

    <template v-if="isSearched">
      <CspRadioGroup
        v-if="roleOptions.length > 1"
        :model-value="role"
        :label="roleLabel"
        name="role"
        :options="roleOptions"
        @update:model-value="role = $event"
      />
      <slot name="fields" />
    </template>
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
