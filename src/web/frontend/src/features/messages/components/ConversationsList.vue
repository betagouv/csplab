<script setup lang="ts">
import type { Conversation, ConversationRouteNames } from '../types'
import { RouterLink, useRoute } from 'vue-router'
import CspSkeleton from '@/components/base/CspSkeleton/CspSkeleton.vue'
import { formatElapsedTime } from '@/utils/date'

const props = withDefaults(defineProps<{
  routes: ConversationRouteNames
  conversations?: Conversation[]
  skeletonRows?: number
}>(), {
  conversations: () => [],
  skeletonRows: 0,
})

const route = useRoute()

function conversationLocation(conversationUuid: string) {
  return {
    name: props.routes.conversation,
    params: { ...route.params, conversationUuid },
  }
}
</script>

<template>
  <div
    v-if="skeletonRows"
    class="conversations-list"
    aria-hidden="true"
  >
    <div
      v-for="row in skeletonRows"
      :key="row"
      class="conversations-list__row"
    >
      <div class="conversations-list__item">
        <CspSkeleton
          width="60%"
          variant="text"
        />
        <CspSkeleton
          width="90%"
          variant="text"
        />
        <CspSkeleton
          width="40%"
          variant="text"
          class="conversations-list__meta"
        />
      </div>
    </div>
  </div>
  <ul
    v-else
    class="conversations-list"
  >
    <li
      v-for="conversation in conversations"
      :key="conversation.uuid"
      class="conversations-list__row"
    >
      <RouterLink
        :to="conversationLocation(conversation.uuid)"
        class="conversations-list__item"
      >
        <span class="conversations-list__heading">
          <span
            v-if="conversation.is_unread"
            class="conversations-list__unread-dot"
            aria-hidden="true"
          />
          <span
            v-if="conversation.is_unread"
            class="sr-only"
          >Non lue :</span>
          <span class="conversations-list__objet">{{ conversation.objet }}</span>
        </span>
        <span class="conversations-list__preview">{{ conversation.last_message_content }}</span>
        <span class="conversations-list__meta">
          {{ conversation.last_message_author }} • {{ formatElapsedTime(conversation.last_message_created_at) }}
        </span>
      </RouterLink>
    </li>
  </ul>
</template>

<style scoped lang="scss">
@use '@/styles/forced-colors';

.conversations-list {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;
}

.conversations-list__row {
  border-bottom: 1px solid var(--csp-divider-color);
}

.conversations-list__item {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  padding: var(--csp-space-3) var(--csp-space-4);
  color: inherit;
  text-decoration: none;
  background-image: none;
  transition: background-color var(--csp-motion-duration-state);

  &:where([href]):hover {
    background-color: var(--background-alt-grey);
  }

  /* inset: the scrolling pane clips an outline drawn outside the row */
  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: -2px;
  }
}

.conversations-list__item[aria-current='page'] {
  border-inline-start: 0.25rem solid var(--border-active-blue-france);
  background-color: var(--background-open-blue-france);
  padding-inline-start: calc(var(--csp-space-4) - 0.25rem);
}

.conversations-list__heading {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  min-width: 0;
}

.conversations-list__unread-dot {
  flex-shrink: 0;
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background-color: var(--background-action-high-blue-france);

  @include forced-colors.fill;
}

.conversations-list__objet {
  overflow: hidden;
  font-weight: var(--csp-font-weight-bold);
  white-space: nowrap;
  text-overflow: ellipsis;
}

.conversations-list__preview,
.conversations-list__meta {
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.conversations-list__meta {
  color: var(--text-mention-grey);
  font-size: 0.75rem;
}
</style>
