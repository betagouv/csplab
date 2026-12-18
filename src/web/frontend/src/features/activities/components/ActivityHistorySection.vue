<script setup lang="ts">
import type { Activity } from '../types'
import type { ActivityLinkScope } from '../utils/activityLocation'
import type { ActivityContext } from '../utils/activityPhrase'
import { computed } from 'vue'
import CspPagination from '@/components/base/CspPagination/CspPagination.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { pluralize } from '@/utils/format'
import { ACTIVITIES_PAGE_SIZE } from '../constants/activity'
import ActivityList from './ActivityList.vue'

const props = defineProps<{
  title: string
  description: string
  emptyTitle: string
  context: ActivityContext
  scope: ActivityLinkScope
  activities: Activity[]
  count: number
  pending: boolean
  error: unknown
}>()

const page = defineModel<number>('page', { required: true })

const showSkeleton = useMinimumPending(computed(() => props.pending))

const countLabel = computed(() => `${props.count} ${pluralize(props.count, 'activité récente', 'activités récentes')}`)

const pageCount = computed(() => Math.ceil(props.count / ACTIVITIES_PAGE_SIZE))
</script>

<template>
  <section class="activity-history-section">
    <div class="activity-history-section__intro">
      <h2 class="activity-history-section__title">
        {{ title }}
      </h2>
      <p class="activity-history-section__description">
        {{ description }}
      </p>
    </div>
    <p
      v-if="count > 0"
      class="activity-history-section__count"
    >
      {{ countLabel }}
    </p>
    <ActivityList
      :activities="activities"
      :pending="showSkeleton"
      :error="error"
      :skeleton-count="5"
      :empty-title="emptyTitle"
      :context="context"
      :scope="scope"
    />
    <CspPagination
      v-if="pageCount > 1"
      v-model:page="page"
      :page-count="pageCount"
      class="activity-history-section__pagination"
    />
  </section>
</template>

<style scoped lang="scss">
.activity-history-section__intro {
  margin-bottom: var(--csp-space-5);
}

.activity-history-section__title {
  margin: 0 0 var(--csp-space-2);
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
}

.activity-history-section__description {
  max-width: 65ch;
  margin: 0;
  font-size: var(--csp-font-size-base);
  color: var(--text-mention-grey);
}

.activity-history-section__count {
  margin: 0 0 var(--csp-space-4);
  font-size: var(--csp-font-size-base);
  font-weight: var(--csp-font-weight-medium);
  color: var(--text-mention-grey);
}

.activity-history-section__pagination {
  margin-top: var(--csp-space-5);
}
</style>
