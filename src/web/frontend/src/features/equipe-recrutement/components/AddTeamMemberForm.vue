<script setup lang="ts">
import type { RecrutementRole } from '../types'
import type { CspRadioGroupOption } from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import type { AgentSearchStatus } from '@/features/agents/composables/useFindOrCreateAgent'
import type { AgentRecherche } from '@/features/agents/types'
import { ref } from 'vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import AgentAddForm from '@/features/agents/components/AgentAddForm.vue'
import TagSelect from '@/features/tags/components/TagSelect.vue'

defineProps<{
  options: CspRadioGroupOption<RecrutementRole>[]
  status: AgentSearchStatus
  agent?: AgentRecherche | null
  searching?: boolean
  submitting?: boolean
  emailError?: string
  organismeUuid: string
  tagsEditable: boolean
}>()

const emit = defineEmits<{
  search: [email: string]
  add: [role: RecrutementRole, tagUuid: string | null]
  reset: []
  cancel: []
}>()

const role = ref<RecrutementRole>('contributeur')
const tagUuid = ref<string | null>(null)
</script>

<template>
  <AgentAddForm
    :status="status"
    :agent="agent"
    :searching="searching"
    :submitting="submitting"
    :email-error="emailError"
    submit-label="Ajouter le membre"
    @search="emit('search', $event)"
    @add="emit('add', role, tagUuid)"
    @reset="emit('reset')"
    @cancel="emit('cancel')"
  >
    <template #fields>
      <CspRadioGroup
        v-if="options.length > 1"
        v-model="role"
        label="Rôle dans le recrutement"
        name="role"
        :options="options"
      />
      <TagSelect
        v-if="tagsEditable"
        v-model="tagUuid"
        :organisme-uuid="organismeUuid"
        category="recrutement_agent"
      />
    </template>
  </AgentAddForm>
</template>
