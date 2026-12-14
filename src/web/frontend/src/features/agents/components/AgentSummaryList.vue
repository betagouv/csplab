<script setup lang="ts">
import type { AgentSummary } from '../types'
import { computed } from 'vue'
import CspPopover from '@/components/base/CspPopover/CspPopover.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import { formatPersonName, pluralize } from '@/utils/format'

const props = defineProps<{
  agents: AgentSummary[]
  subject: string
}>()

const names = computed(() =>
  props.agents
    .filter(agent => !agent.pending)
    .map(agent => formatPersonName(agent))
    .join(', '),
)

const invitations = computed(() => props.agents.filter(agent => agent.pending))

const invitationsLabel = computed(() => {
  const count = invitations.value.length
  return `+${count} ${pluralize(count, 'invitation')} en attente`
})
</script>

<template>
  <div class="agent-summary-list">
    <span v-if="names">{{ names }}</span>
    <slot
      v-else
      name="empty"
    />
    <CspPopover
      v-if="invitations.length > 0"
      side="bottom"
      align="start"
    >
      <template #trigger>
        <CspTag
          variant="clickable"
          size="sm"
          :label="invitationsLabel"
          :aria-label="`${invitationsLabel} pour ${subject}`"
        />
      </template>
      <ul
        class="agent-summary-list__invitations"
        aria-label="Invitations en attente"
      >
        <li
          v-for="invitation in invitations"
          :key="invitation.uuid"
        >
          {{ invitation.email }}
        </li>
      </ul>
    </CspPopover>
  </div>
</template>

<style scoped lang="scss">
.agent-summary-list {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
}

.agent-summary-list__invitations {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  margin: 0;
  padding: 0;
  list-style: none;
  overflow-wrap: anywhere;
}
</style>
