<script setup lang="ts">
import type { LabelledEventName } from '../constants/activity'
import type { Activity, ActivityEventName } from '../types'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspSkeleton from '@/components/base/CspSkeleton/CspSkeleton.vue'
import { formatElapsedTime } from '@/utils/date'
import { formatPersonName } from '@/utils/format'
import { ACTIVITY_ICONS, ACTIVITY_LABELS, DEFAULT_ACTIVITY } from '../constants/activity'

defineProps<{
  activities: Activity[]
  pending: boolean
  error: unknown
  skeletonCount: number
  emptyTitle: string
}>()

function isKnown(eventName: ActivityEventName): eventName is LabelledEventName {
  return eventName in ACTIVITY_LABELS
}

function label(activity: Activity): string {
  return isKnown(activity.event_name) ? ACTIVITY_LABELS[activity.event_name] : DEFAULT_ACTIVITY.label
}

function icon(activity: Activity): string {
  return isKnown(activity.event_name) ? ACTIVITY_ICONS[activity.event_name] : DEFAULT_ACTIVITY.icon
}

function author(activity: Activity): string {
  return formatPersonName({ prenom: activity.utilisateur_prenom, nom: activity.utilisateur_nom })
}
</script>

<template>
  <CspAsyncSection
    :pending="pending"
    :error="error"
    loading-label="Chargement des activités"
    error-title="Les activités n'ont pas pu être chargées."
  >
    <template #skeleton>
      <div class="activity-list">
        <div
          v-for="index in skeletonCount"
          :key="index"
          class="activity-list__item"
        >
          <CspSkeleton
            width="1.75rem"
            height="1.75rem"
            class="activity-list__icon-skeleton"
          />
          <div class="activity-list__content">
            <CspSkeleton
              width="10rem"
              height="1.225rem"
            />
            <CspSkeleton
              width="7rem"
              height="1.05rem"
            />
          </div>
        </div>
      </div>
    </template>

    <CspEmptyState
      v-if="activities.length === 0"
      icon="ri:history-line"
      :title="emptyTitle"
    />
    <ol
      v-else
      class="activity-list"
    >
      <li
        v-for="activity in activities"
        :key="`${activity.event_name}-${activity.occurred_at}`"
        class="activity-list__item"
      >
        <span class="activity-list__icon">
          <CspIcon
            :name="icon(activity)"
            :size="14"
            aria-hidden="true"
          />
        </span>
        <div class="activity-list__content">
          <p class="activity-list__label">
            {{ label(activity) }}
          </p>
          <p class="activity-list__meta">
            <span v-if="author(activity)">par {{ author(activity) }}</span>
            <time :datetime="activity.occurred_at">{{ formatElapsedTime(activity.occurred_at) }}</time>
          </p>
        </div>
      </li>
    </ol>
  </CspAsyncSection>
</template>

<style scoped lang="scss">
.activity-list {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  list-style: none;
}

.activity-list__item {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-3);
}

.activity-list__icon {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  width: 1.75rem;
  height: 1.75rem;
  color: var(--text-action-high-grey);
  background-color: var(--background-alt-grey);
  border-radius: 50%;
}

.activity-list__item .activity-list__icon-skeleton {
  flex-shrink: 0;
  border-radius: 50%;
}

.activity-list__content {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  min-width: 0;
  padding-top: var(--csp-space-1);
}

.activity-list__label {
  margin: 0;
  font-size: var(--csp-font-size-base);
  line-height: 1.4;
  color: var(--text-default-grey);
}

.activity-list__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: var(--csp-font-size-xs);
  line-height: 1.4;
  color: var(--text-mention-grey);
}
</style>
