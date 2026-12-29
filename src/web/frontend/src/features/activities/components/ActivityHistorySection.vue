<script setup lang="ts">
import type { ComponentPublicInstance } from 'vue'
import type { Activity, ActivityEventType } from '../types'
import type { ActivityLinkScope } from '../utils/activityLocation'
import type { ActivityContext, MotifRefusLabels } from '../utils/activityPhrase'
import { computed, useTemplateRef } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspPagination from '@/components/base/CspPagination/CspPagination.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { useDisclosure } from '@/composables/ui/useDisclosure'
import { pluralize } from '@/utils/format'
import { useActivityFiltersDraft } from '../composables/useActivityFilters'
import { ACTIVITIES_PAGE_SIZE, EVENT_TYPE_LABELS } from '../constants/activity'
import ActivityFiltersDrawer from './ActivityFiltersDrawer.vue'
import ActivityList from './ActivityList.vue'

const props = withDefaults(defineProps<{
  title: string
  description: string
  emptyTitle: string
  context: ActivityContext
  scope: ActivityLinkScope
  motifLabels?: MotifRefusLabels
  availableTypes: ActivityEventType[]
  activities: Activity[]
  count: number
  pending: boolean
  error: unknown
}>(), {
  motifLabels: () => new Map(),
})

const page = defineModel<number>('page', { required: true })
const eventTypes = defineModel<ActivityEventType[]>('eventTypes', { required: true })

const showSkeleton = useMinimumPending(computed(() => props.pending))

const countLabel = computed(() => `${props.count} ${pluralize(props.count, 'activité')}`)

const pageCount = computed(() => Math.ceil(props.count / ACTIVITIES_PAGE_SIZE))

const eventTypeOptions = computed(() => props.availableTypes.map(value => ({ value, label: EVENT_TYPE_LABELS[value] })))

const filtered = computed(() => eventTypes.value.length > 0)

const { draft, canReset, syncDraft, apply, reset } = useActivityFiltersDraft(eventTypes, () => props.availableTypes)

const { isOpen: isFiltersDrawerOpen, open: openFiltersDrawer, close: closeFiltersDrawer } = useDisclosure()

const filtersButton = useTemplateRef<ComponentPublicInstance>('filtersButton')

function openFilters() {
  syncDraft()
  openFiltersDrawer()
}

function applyFilters() {
  apply()
  closeFiltersDrawer()
}

function resetFromEmptyState() {
  reset()
  const button: HTMLElement | undefined = filtersButton.value?.$el
  button?.focus()
}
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
    <CspTableToolbar
      v-if="showSkeleton || filtered || count > 0"
      :bordered="false"
      :count="error ? undefined : countLabel"
      :pending="showSkeleton"
    >
      <CspButton
        ref="filtersButton"
        :label="filtered ? 'Filtres (1)' : 'Filtres'"
        variant="tertiary"
        icon="ri:filter-line"
        is-icon-left
        @click="openFilters"
      />
    </CspTableToolbar>
    <ActivityList
      :activities="activities"
      :pending="showSkeleton"
      :error="error"
      :skeleton-count="5"
      :empty-title="filtered ? 'Aucune activité ne correspond aux filtres.' : emptyTitle"
      :context="context"
      :scope="scope"
      :motif-labels="motifLabels"
    >
      <template
        v-if="filtered"
        #empty-action
      >
        <CspButton
          label="Réinitialiser les filtres"
          variant="tertiary"
          @click="resetFromEmptyState"
        />
      </template>
    </ActivityList>
    <CspPagination
      v-if="pageCount > 1"
      v-model:page="page"
      :page-count="pageCount"
      class="activity-history-section__pagination"
    />
    <ActivityFiltersDrawer
      v-model:open="isFiltersDrawerOpen"
      v-model:event-types="draft"
      :event-type-options="eventTypeOptions"
      :can-reset="canReset"
      @apply="applyFilters"
      @reset="reset"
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

.activity-history-section__pagination {
  margin-top: var(--csp-space-5);
}
</style>
