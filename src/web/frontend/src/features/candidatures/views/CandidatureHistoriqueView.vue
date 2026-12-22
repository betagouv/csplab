<script setup lang="ts">
import type { CandidatureParams } from '@/api/params'
import { computed } from 'vue'
import CspSkeleton from '@/components/base/CspSkeleton/CspSkeleton.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import ActivityList from '@/features/activities/components/ActivityList.vue'
import { pluralize } from '@/utils/format'
import { useActivityLinkScope } from '../composables/useActivityLinkScope'
import { useCandidatureActivites } from '../composables/useCandidatureActivites'
import { ACTIVITIES_EMPTY_TITLE } from '../constants/candidature'

const props = defineProps<{
  candidature: CandidatureParams
}>()

const HISTORIQUE_SKELETON_COUNT = 5

const { activites, total, motifLabels, pending, error } = useCandidatureActivites(() => props.candidature)

const showSkeleton = useMinimumPending(pending)

const { scope } = useActivityLinkScope(() => props.candidature)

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
      :motif-labels="motifLabels"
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
