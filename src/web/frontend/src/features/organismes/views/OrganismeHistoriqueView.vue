<script setup lang="ts">
import { computed } from 'vue'
import ActivityHistorySection from '@/features/activities/components/ActivityHistorySection.vue'
import { useRouteOrganisme } from '@/stores/routeOrganisme'
import { useOrganismeActivities } from '../composables/useOrganismeActivities'

const props = defineProps<{
  organismeUuid: string
}>()

const { page, activities, count, pending, error } = useOrganismeActivities(() => props)

const { canOnOrganisme } = useRouteOrganisme()

const scope = computed(() => ({
  organismeUuid: props.organismeUuid,
  canCustomizeRecrutementEtapes: canOnOrganisme('update_recrutement_etapes'),
}))
</script>

<template>
  <ActivityHistorySection
    v-model:page="page"
    title="Historique d'activité de l'organisme"
    description="Retrouvez les actions effectuées dans l'ATS pour assurer la traçabilité des modifications, des accès et des opérations réalisées par les utilisateurs."
    empty-title="Aucune activité sur cet organisme."
    context="organisme"
    :scope="scope"
    :activities="activities"
    :count="count"
    :pending="pending"
    :error="error"
  />
</template>
