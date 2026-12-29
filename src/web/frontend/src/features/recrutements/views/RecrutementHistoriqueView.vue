<script setup lang="ts">
import { computed } from 'vue'
import ActivityHistorySection from '@/features/activities/components/ActivityHistorySection.vue'
import { useActivityFilters } from '@/features/activities/composables/useActivityFilters'
import { RECRUTEMENT_EVENT_TYPES } from '@/features/activities/constants/activity'
import { can } from '@/utils/authorizedActions'
import { useRecrutementActivities } from '../composables/useRecrutementActivities'
import { useRecrutementDetail } from '../composables/useRecrutementDetail'

const props = defineProps<{
  organismeUuid: string
  recrutementUuid: string
}>()

const { page, eventTypes } = useActivityFilters(RECRUTEMENT_EVENT_TYPES)

const { activities, count, motifLabels, pending, error } = useRecrutementActivities(() => ({
  ...props,
  page: page.value,
  eventTypes: eventTypes.value,
}))

const { recrutementDetail } = useRecrutementDetail(() => props)

const scope = computed(() => ({
  organismeUuid: props.organismeUuid,
  recrutementUuid: props.recrutementUuid,
  canCustomizeRecrutementEtapes: can(recrutementDetail.value?.authorized_actions, 'update_recrutement_etapes'),
}))
</script>

<template>
  <ActivityHistorySection
    v-model:page="page"
    v-model:event-types="eventTypes"
    title="Toutes les activités de ce recrutement"
    description="Assurer la traçabilité des modifications, des accès et des opérations réalisées par l'équipe de recrutement."
    empty-title="Aucune activité sur ce recrutement."
    context="recrutement"
    :scope="scope"
    :motif-labels="motifLabels"
    :available-types="RECRUTEMENT_EVENT_TYPES"
    :activities="activities"
    :count="count"
    :pending="pending"
    :error="error"
  />
</template>
