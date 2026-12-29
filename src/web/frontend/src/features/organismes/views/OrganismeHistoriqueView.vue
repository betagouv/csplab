<script setup lang="ts">
import { computed } from 'vue'
import ActivityHistorySection from '@/features/activities/components/ActivityHistorySection.vue'
import { useActivityFilters } from '@/features/activities/composables/useActivityFilters'
import { ORGANISME_EVENT_TYPES } from '@/features/activities/constants/activity'
import { useOrganismeActivities } from '../composables/useOrganismeActivities'

const props = defineProps<{
  organismeUuid: string
}>()

const { page, eventTypes } = useActivityFilters(ORGANISME_EVENT_TYPES)

const { activities, count, pending, error } = useOrganismeActivities(() => ({
  ...props,
  page: page.value,
  eventTypes: eventTypes.value,
}))

const scope = computed(() => ({
  organismeUuid: props.organismeUuid,
  canCustomizeRecrutementEtapes: true,
}))
</script>

<template>
  <ActivityHistorySection
    v-model:page="page"
    v-model:event-types="eventTypes"
    title="Historique d'activité de l'organisme"
    description="Retrouvez les actions effectuées dans l'ATS pour assurer la traçabilité des modifications, des accès et des opérations réalisées par les utilisateurs."
    empty-title="Aucune activité sur cet organisme."
    context="organisme"
    :scope="scope"
    :available-types="ORGANISME_EVENT_TYPES"
    :activities="activities"
    :count="count"
    :pending="pending"
    :error="error"
  />
</template>
