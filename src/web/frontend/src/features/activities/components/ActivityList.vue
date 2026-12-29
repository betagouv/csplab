<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router'
import type { Activity } from '../types'
import type { ActivityLinkScope } from '../utils/activityLocation'
import type { ActivityContext, ActivityPhrasePart, MotifRefusLabels } from '../utils/activityPhrase'
import { RouterLink } from 'vue-router'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspSkeleton from '@/components/base/CspSkeleton/CspSkeleton.vue'
import { formatElapsedTime } from '@/utils/date'
import { formatPersonName } from '@/utils/format'
import { ACTIVITY_ICONS, DEFAULT_ACTIVITY_ICON, DEFAULT_ACTIVITY_PHRASE, SYSTEM_AUTHOR } from '../constants/activity'
import { activityLocation } from '../utils/activityLocation'
import { activityPhrase } from '../utils/activityPhrase'

const props = defineProps<{
  activities: Activity[]
  context: ActivityContext
  scope: ActivityLinkScope
  motifLabels: MotifRefusLabels
  pending: boolean
  error: unknown
  skeletonCount: number
  emptyTitle: string
}>()

interface DisplayedPart extends ActivityPhrasePart {
  to?: RouteLocationRaw
}

function phrase(activity: Activity): DisplayedPart[] {
  const parts = activityPhrase(activity, props.context, props.motifLabels) ?? [{ text: DEFAULT_ACTIVITY_PHRASE }]
  return parts.map(part => ({ ...part, to: part.link && activityLocation(part.link, props.scope) }))
}

function icon(activity: Activity): string {
  return ACTIVITY_ICONS[activity.event_name] ?? DEFAULT_ACTIVITY_ICON
}

function author(activity: Activity): string {
  if (activity.actor_type === 'systeme') {
    return SYSTEM_AUTHOR
  }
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
    >
      <template
        v-if="$slots['empty-action']"
        #action
      >
        <slot name="empty-action" />
      </template>
    </CspEmptyState>
    <ol
      v-else
      class="activity-list"
    >
      <li
        v-for="activity in activities"
        :key="`${activity.event_name}-${activity.object_id}-${activity.occurred_at}`"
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
          <p class="activity-list__phrase">
            <span
              v-if="author(activity)"
              class="activity-list__author"
            >{{ `${author(activity)} ` }}</span>
            <template
              v-for="(part, index) in phrase(activity)"
              :key="index"
            >
              <RouterLink
                v-if="part.to"
                :to="part.to"
                class="activity-list__link"
              >
                {{ part.text }}
              </RouterLink>
              <component
                :is="part.strong ? 'strong' : 'span'"
                v-else
              >
                {{ part.text }}
              </component>
            </template>
          </p>
          <time
            :datetime="activity.occurred_at"
            class="activity-list__time"
          >
            {{ formatElapsedTime(activity.occurred_at) }}
          </time>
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
  border: 1px solid var(--csp-surface-border-color);
  border-radius: var(--csp-surface-radius);
}

.activity-list__item .activity-list__icon-skeleton {
  flex-shrink: 0;
}

.activity-list__content {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  min-width: 0;
  padding-top: var(--csp-space-1);
}

.activity-list__phrase {
  margin: 0;
  overflow-wrap: anywhere;
  font-size: var(--csp-font-size-base);
  line-height: 1.4;
  color: var(--text-default-grey);
}

.activity-list__author {
  color: var(--text-mention-grey);
}

.activity-list__link {
  font-weight: var(--csp-font-weight-bold);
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

.activity-list__time {
  font-size: var(--csp-font-size-xs);
  line-height: 1.4;
  color: var(--text-mention-grey);
}
</style>
