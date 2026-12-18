<script setup lang="ts">
import ActivityHistorySection from '@/features/activities/components/ActivityHistorySection.vue'
import { useRecrutementActivities } from '../composables/useRecrutementActivities'

const props = defineProps<{
  organismeUuid: string
  recrutementUuid: string
}>()

const { page, activities, count, pending, error } = useRecrutementActivities(() => props)
</script>

<template>
  <ActivityHistorySection
    v-model:page="page"
    title="Toutes les activités de ce recrutement"
    description="Assurer la traçabilité des modifications, des accès et des opérations réalisées par l'équipe de recrutement."
    empty-title="Aucune activité sur ce recrutement."
    context="recrutement"
    :scope="{ organismeUuid, recrutementUuid }"
    :activities="activities"
    :count="count"
    :pending="pending"
    :error="error"
  />
</template>
