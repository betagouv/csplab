<script setup lang="ts">
import type { CandidatureParams } from '@/api/params'
import type { ActivityLinkScope } from '@/features/activities/utils/activityLocation'
import { computed } from 'vue'
import CspSkeleton from '@/components/base/CspSkeleton/CspSkeleton.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import ActivityList from '@/features/activities/components/ActivityList.vue'
import { pluralize } from '@/utils/format'
import { useCandidatureActivites } from '../composables/useCandidatureActivites'
import { useCandidaturePanelRoutes } from '../composables/useCandidaturePanelRoutes'
import { ACTIVITIES_EMPTY_TITLE } from '../constants/candidature'

const props = defineProps<{
  candidature: CandidatureParams
}>()

const HISTORIQUE_SKELETON_COUNT = 5

const { activites, total, pending, error } = useCandidatureActivites(() => props.candidature)

const showSkeleton = useMinimumPending(pending)

const { layout } = useCandidaturePanelRoutes()

const scope = computed<ActivityLinkScope>(() => ({
  organismeUuid: props.candidature.organismeUuid,
  recrutementUuid: props.candidature.recrutementUuid,
  candidaturesLayout: layout.value,
}))

const title = computed(() => `${total.value} ${pluralize(total.value, 'activité récente', 'activités récentes')}`)
</script>

<template>
  <section class="candidature-historique">
    <CspSkeleton
      v-if="showSkeleton"
      width="8rem"
      height="1.25rem"
      class="candidature-historique__skeleton"
    />
    <h3
      v-else-if="total > 0"
      class="candidature-historique__title"
    >
      {{ title }}
    </h3>
    <ActivityList
      :activities="activites"
      :pending="showSkeleton"
      :error="error"
      :skeleton-count="HISTORIQUE_SKELETON_COUNT"
      :empty-title="ACTIVITIES_EMPTY_TITLE"
      context="candidature"
      :scope="scope"
    />
  </section>
</template>

<style scoped lang="scss">
.candidature-historique__skeleton {
  margin-bottom: var(--csp-space-4);
}

.candidature-historique__title {
  margin: 0 0 var(--csp-space-4);
  font-size: 0.875rem;
  font-weight: var(--csp-font-weight-medium);
  color: var(--text-mention-grey);
}
</style>
