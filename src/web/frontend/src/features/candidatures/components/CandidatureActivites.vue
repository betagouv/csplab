<script setup lang="ts">
import type { CandidatureParams } from '@/api/params'
import type { ActivityLinkScope } from '@/features/activities/utils/activityLocation'
import { computed, useId } from 'vue'
import { RouterLink } from 'vue-router'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import ActivityList from '@/features/activities/components/ActivityList.vue'
import { useCandidatureActivites } from '../composables/useCandidatureActivites'
import { useCandidaturePanelRoutes } from '../composables/useCandidaturePanelRoutes'
import { ACTIVITIES_EMPTY_TITLE, LATEST_ACTIVITES_LIMIT } from '../constants/candidature'
import CandidatureAsideTitle from './CandidatureAsideTitle.vue'

const props = defineProps<{
  candidature: CandidatureParams
  historiqueRouteName: string
}>()

const { activites, pending, error } = useCandidatureActivites(() => props.candidature, LATEST_ACTIVITES_LIMIT)

const showSkeleton = useMinimumPending(pending)
const titleId = useId()

const { layout } = useCandidaturePanelRoutes()

const scope = computed<ActivityLinkScope>(() => ({
  organismeUuid: props.candidature.organismeUuid,
  recrutementUuid: props.candidature.recrutementUuid,
  candidaturesLayout: layout.value,
}))

const historiqueLocation = computed(() => ({
  name: props.historiqueRouteName,
  params: { ...props.candidature },
}))
</script>

<template>
  <section :aria-labelledby="titleId">
    <div class="candidature-activites__header">
      <CandidatureAsideTitle :id="titleId">
        Dernières activités
      </CandidatureAsideTitle>
      <RouterLink
        :to="historiqueLocation"
        class="candidature-activites__link"
      >
        Voir tout
      </RouterLink>
    </div>
    <ActivityList
      :activities="activites"
      :pending="showSkeleton"
      :error="error"
      :skeleton-count="LATEST_ACTIVITES_LIMIT"
      :empty-title="ACTIVITIES_EMPTY_TITLE"
      context="candidature"
      :scope="scope"
    />
  </section>
</template>

<style scoped lang="scss">
.candidature-activites__header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--csp-space-3);
  margin: 0 0 var(--csp-space-3);
}

.candidature-activites__link {
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  text-underline-offset: 0.2em;

  &:hover {
    text-decoration-thickness: 2px;
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}
</style>
