<script setup lang="ts">
import type { SentWithinDays } from '../constants/candidature'
import type { CspCheckboxGroupOption } from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import type { TagSummary } from '@/features/tags/types'
import { computed } from 'vue'
import CspCheckboxGroup from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import CspFiltersDrawer from '@/components/base/CspFiltersDrawer/CspFiltersDrawer.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import TagFilterSelect from '@/features/tags/components/TagFilterSelect.vue'
import { labelOptions, selectModel, withAllOption } from '@/utils/options'
import { SENT_WITHIN_LABELS } from '../constants/candidature'

defineProps<{
  etapeOptions: CspCheckboxGroupOption[]
  availableTags: TagSummary[]
  canReset: boolean
}>()

const emit = defineEmits<{
  apply: []
  reset: []
}>()

const open = defineModel<boolean>('open', { required: true })
const etapes = defineModel<string[]>('etapes', { required: true })
const tags = defineModel<string[]>('tags', { required: true })
const unreadOnly = defineModel<boolean>('unreadOnly', { required: true })
const sentWithinDays = defineModel<SentWithinDays | null>('sentWithinDays', { required: true })

const UNREAD = 'unread'
const UNREAD_OPTIONS: CspCheckboxGroupOption[] = [{ value: UNREAD, label: 'Non lues' }]
const conversations = computed({
  get: () => unreadOnly.value ? [UNREAD] : [],
  set: (values) => {
    unreadOnly.value = values.includes(UNREAD)
  },
})

const sentWithinDaysModel = selectModel(sentWithinDays)
const sentWithinOptions = withAllOption('Toutes les dates', labelOptions(SENT_WITHIN_LABELS))
</script>

<template>
  <CspFiltersDrawer
    v-model:open="open"
    :can-reset="canReset"
    @apply="emit('apply')"
    @reset="emit('reset')"
  >
    <CspCheckboxGroup
      v-model="etapes"
      label="Étapes de recrutement"
      :options="etapeOptions"
    />
    <TagFilterSelect
      v-if="availableTags.length > 0"
      v-model="tags"
      :tags="availableTags"
    />
    <CspCheckboxGroup
      v-model="conversations"
      label="Conversations"
      :options="UNREAD_OPTIONS"
    />
    <CspSelect
      v-model="sentWithinDaysModel"
      label="Date de candidature"
      :options="sentWithinOptions"
    />
  </CspFiltersDrawer>
</template>
