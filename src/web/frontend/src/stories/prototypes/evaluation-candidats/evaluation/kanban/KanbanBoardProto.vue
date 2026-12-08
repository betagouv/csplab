<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : copie du kanban de l'application, pour afficher le rappel du classement sur les cartes */
import type { KanbanDropEvent } from '@/composables/dnd/useKanbanDnd'
import type { KanbanColumn } from '@/features/candidatures/types'
import { ref, watch } from 'vue'
import { useKanbanBoardAutoScroll, useKanbanBoardMonitor } from '@/composables/dnd/useKanbanDnd'
import { etapesReceivingCandidatures } from '@/features/candidatures/utils/kanban'
import CandidatureKanbanColumn from './KanbanColumnProto.vue'

const props = defineProps<{
  etapes: KanbanColumn[]
  boardId: string
  isColumnSelected: (etapeUuid: string) => boolean
  canChangeEtape: boolean
}>()

const emit = defineEmits<{
  move: [event: KanbanDropEvent]
  toggleColumnSelection: [etape: KanbanColumn]
}>()

const boardRef = ref<HTMLElement | null>(null)

useKanbanBoardMonitor({
  boardId: props.boardId,
  onDrop: (event) => {
    if (event.sourceColumnId !== event.targetColumnId) {
      emit('move', event)
    }
  },
})

useKanbanBoardAutoScroll({ element: boardRef })

const columns = new Map<string, InstanceType<typeof CandidatureKanbanColumn>>()

function setColumn(etapeUuid: string, column: unknown): void {
  if (column) {
    columns.set(etapeUuid, column as InstanceType<typeof CandidatureKanbanColumn>)
  }
  else {
    columns.delete(etapeUuid)
  }
}

watch(() => props.etapes, (etapes, previousEtapes) => {
  for (const etapeUuid of etapesReceivingCandidatures(previousEtapes, etapes)) {
    columns.get(etapeUuid)?.scrollToEnd()
  }
}, { flush: 'post' })
</script>

<template>
  <div
    ref="boardRef"
    class="candidatures-kanban-board"
  >
    <CandidatureKanbanColumn
      v-for="etape in etapes"
      :key="etape.uuid"
      :ref="column => setColumn(etape.uuid, column)"
      :etape="etape"
      :board-id="boardId"
      :is-selected="isColumnSelected(etape.uuid)"
      :can-change-etape="canChangeEtape"
      @toggle-selection="emit('toggleColumnSelection', $event)"
    />
  </div>
</template>

<style scoped lang="scss">
.candidatures-kanban-board {
  display: flex;
  flex: 1;
  gap: var(--csp-kanban-gap);
  overflow-x: auto;
  padding-bottom: var(--csp-kanban-padding-bottom);
  min-height: 0;
}
</style>
