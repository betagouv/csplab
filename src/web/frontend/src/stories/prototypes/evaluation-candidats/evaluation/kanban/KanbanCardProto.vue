<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : copie du kanban de l'application, pour afficher le rappel du classement sur les cartes */
import type { KanbanCard } from '@/features/candidatures/types'
import { computed, ref, toRef, watchEffect } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import CspCard from '@/components/base/CspCard/CspCard.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useDraggableKanbanCard } from '@/composables/dnd/useKanbanDnd'
import { formatCandidatName, formatCandidatTagsLabel } from '@/features/candidatures/format'
import { formatUnreadConversations } from '@/features/messages/format'
import TagList from '@/features/tags/components/TagList.vue'
import { CANDIDATURE_PANEL_ROUTE_NAMES } from '@/router/names'
import { formatElapsedDays } from '@/utils/date'
import RappelClassement from '../../shared/RappelClassement.vue'
import { styleRappel } from '../../shared/styleRappel'

const props = defineProps<{
  candidature: KanbanCard
  boardId: string
  columnId: string
  canChangeEtape: boolean
}>()

const cardComponentRef = ref<InstanceType<typeof CspCard> | null>(null)
const cardRef = ref<HTMLElement | null>(null)

watchEffect(() => {
  cardRef.value = (cardComponentRef.value?.$el as HTMLElement | undefined) ?? null
})

const route = useRoute()

const panelLocation = computed(() => ({
  name: CANDIDATURE_PANEL_ROUTE_NAMES.kanban.tabs.candidature,
  params: { ...route.params, candidatureUuid: props.candidature.uuid },
}))

const messagesLocation = computed(() => ({
  name: CANDIDATURE_PANEL_ROUTE_NAMES.kanban.tabs.messages,
  params: { ...route.params, candidatureUuid: props.candidature.uuid },
}))

const isCurrent = computed(() => route.params.candidatureUuid === props.candidature.uuid)

const { isDragging, isJustMoved, isDropWaiting } = useDraggableKanbanCard({
  element: cardRef,
  boardId: props.boardId,
  columnId: props.columnId,
  cardId: props.candidature.uuid,
  enabled: toRef(() => props.canChangeEtape),
})
</script>

<template>
  <CspCard
    ref="cardComponentRef"
    as="article"
    size="sm"
    class="candidature-kanban-card"
    :class="{
      'candidature-kanban-card--rappel-coin': styleRappel === 'coin' || styleRappel === 'coin-pouce',
      'candidature-kanban-card--rappel-pouce': styleRappel === 'coin-pouce',
      'candidature-kanban-card--dragging': isDragging,
      'candidature-kanban-card--current': isCurrent,
      'candidature-kanban-card--moved': isJustMoved,
      'candidature-kanban-card--drop-waiting': isDropWaiting,
    }"
    :aria-current="isCurrent ? 'true' : undefined"
  >
    <template #title>
      <!-- draggable="false": the card starts the drag, not the link -->
      <RouterLink
        :to="panelLocation"
        draggable="false"
        class="candidature-kanban-card__link"
        :data-candidature-uuid="candidature.uuid"
      >
        {{ formatCandidatName(candidature.candidat) }}
      </RouterLink>
      <!-- Proto : rang en haut à droite (variante « coin »). -->
      <RappelClassement
        v-if="styleRappel === 'coin' || styleRappel === 'coin-pouce'"
        :candidature-uuid="candidature.uuid"
      />
    </template>
    <p class="candidature-kanban-card__date">
      <CspIcon
        name="ri:calendar-line"
        class="candidature-kanban-card__date-icon"
        :size="14"
        aria-hidden="true"
      />
      {{ formatElapsedDays(candidature.date_soumission) }}
      <!-- Proto : rappel du classement sur la ligne de la date (variante « discret »). -->
      <RappelClassement
        v-if="styleRappel === 'discret'"
        :candidature-uuid="candidature.uuid"
      />
    </p>
    <!-- Proto : rappel du classement en pastilles (1re version, Alice, 08/12/2026). -->
    <RappelClassement
      v-if="styleRappel === 'pastilles'"
      :candidature-uuid="candidature.uuid"
    />
    <TagList
      v-if="candidature.tags.length > 0"
      :tags="candidature.tags"
      :max-lines="2"
      :aria-label="formatCandidatTagsLabel(candidature.candidat)"
      class="candidature-kanban-card__tags"
    />
    <template
      v-if="candidature.unread_conversations"
      #footer
    >
      <RouterLink
        :to="messagesLocation"
        draggable="false"
        class="candidature-kanban-card__messages"
      >
        <CspIcon
          name="ri:mail-unread-fill"
          :size="16"
        />
        <span class="candidature-kanban-card__messages-label">{{ formatUnreadConversations(candidature.unread_conversations) }}</span>
        <CspIcon
          name="ri:arrow-right-line"
          :size="16"
        />
      </RouterLink>
    </template>
  </CspCard>
</template>

<style scoped lang="scss">
.candidature-kanban-card {
  --candidature-kanban-card-shadow: var(--csp-raised-shadow);

  box-shadow:
    var(--candidature-kanban-card-shadow),
    inset 0 0 0 1px var(--csp-raised-border-color);
  transition:
    background-color var(--csp-motion-duration-state),
    box-shadow var(--csp-motion-duration-state);
  cursor: grab;

  &:active {
    cursor: grabbing;
  }
}

.csp-card.candidature-kanban-card {
  --csp-card-radius: var(--csp-raised-radius);
}

.candidature-kanban-card:hover {
  --csp-card-bg: var(--csp-raised-background-hover);
  --candidature-kanban-card-shadow: var(--csp-raised-shadow-hover);
}

/* inset: the scrolling column clips an outline drawn outside the card */
.candidature-kanban-card:has(.candidature-kanban-card__link:focus-visible) {
  outline: 2px solid var(--csp-focus-ring-color);
  outline-offset: -2px;
}

.candidature-kanban-card--current {
  box-shadow:
    var(--candidature-kanban-card-shadow),
    inset 0 0 0 2px var(--border-plain-info);
}

/* above its neighbours while it plays the drop motion */
.candidature-kanban-card--moved {
  z-index: 1;
  animation: var(--csp-motion-raised-drop);
}

.candidature-kanban-card--drop-waiting {
  animation-play-state: paused;
}

/* the pointer stays over the card it picks up: the drag state wins over the hover state */
.candidature-kanban-card--dragging,
.candidature-kanban-card--dragging:hover {
  --candidature-kanban-card-shadow: var(--csp-raised-shadow-drag);

  opacity: var(--csp-raised-opacity-drag);
}

.candidature-kanban-card__link {
  color: inherit;
  text-decoration: none;
  background-image: none;
  outline: none;

  &::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
  }
}

// Proto : place pour le rang en haut à droite.
.candidature-kanban-card--rappel-coin {
  position: relative;

  .candidature-kanban-card__link {
    padding-right: 2rem;
  }
}

.candidature-kanban-card--rappel-pouce {
  position: relative;

  .candidature-kanban-card__link {
    padding-right: 3.25rem;
  }
}

.candidature-kanban-card__date {
  display: flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin: var(--csp-space-2) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.candidature-kanban-card__date-icon {
  flex-shrink: 0;
}

/* the stretched link of the card takes the clicks on the tags, except on the count */
.candidature-kanban-card__tags {
  margin-top: var(--csp-space-2);
  pointer-events: none;

  :deep(.tag-list__more) {
    position: relative;
    z-index: 1;
    pointer-events: auto;
  }
}

.candidature-kanban-card__messages {
  position: relative;
  z-index: 1;
  display: flex;
  flex: 1;
  align-items: center;
  gap: var(--csp-space-2);
  padding-top: var(--csp-space-2);
  border-top: 1px solid var(--csp-divider-color);
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
  text-decoration: none;
  background-image: none;
}

.candidature-kanban-card__messages-label {
  flex: 1;
}
</style>
