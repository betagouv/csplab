import type { Ref } from 'vue'
import { autoScrollForElements } from '@atlaskit/pragmatic-drag-and-drop-auto-scroll/element'
import { draggable, dropTargetForElements, monitorForElements } from '@atlaskit/pragmatic-drag-and-drop/adapter/element-adapter'
import { onMounted, onUnmounted, ref, watch } from 'vue'

export const KANBAN_CARD_TYPE = 'kanban-card' as const

export interface KanbanCardData {
  type: typeof KANBAN_CARD_TYPE
  boardId: string
  columnId: string
  cardId: string
}

export interface KanbanDropEvent {
  sourceColumnId: string
  targetColumnId: string
  cardId: string
}

interface UseDraggableKanbanCardOptions {
  element: Ref<HTMLElement | null>
  boardId: string
  columnId: string
  cardId: string
  enabled?: Ref<boolean>
}

// Share of a dropped card visible in its column from which its drop motion plays
const VISIBLE_RATIO = 0.9

// Card moved last to another column, read by the card that mounts in that column
const lastMovedCard = ref<string | null>(null)

export function markKanbanCardMoved(boardId: string, cardId: string): void {
  lastMovedCard.value = `${boardId}/${cardId}`
}

export function useDraggableKanbanCard(options: UseDraggableKanbanCardOptions) {
  const isDragging = ref(false)
  const enabled = options.enabled ?? ref(true)
  const cardKey = `${options.boardId}/${options.cardId}`
  let isMoved = lastMovedCard.value === cardKey
  if (isMoved) {
    lastMovedCard.value = null
  }
  // True while the card shows its drop motion; the motion waits, on its first frame, until the card is visible
  const isJustMoved = ref(false)
  const isDropWaiting = ref(false)

  function settleMove(): void {
    isMoved = false
    isJustMoved.value = false
    isDropWaiting.value = false
    if (lastMovedCard.value === cardKey) {
      lastMovedCard.value = null
    }
  }

  watch(
    [options.element, enabled],
    ([element, isEnabled], _, onCleanup) => {
      if (!element || !isEnabled) {
        return
      }

      // The column scrolls to a card dropped at its end: the drop motion shows its first frame at once and plays when
      // the card is visible. Without a drop motion, the move settles at once; a drop motion can list several
      // animations, and the move settles when the last one ends
      let visibility: IntersectionObserver | null = null
      if (isMoved && getComputedStyle(element).getPropertyValue('--csp-motion-raised-drop').trim() === 'none') {
        settleMove()
      }
      else if (isMoved) {
        isJustMoved.value = true
        isDropWaiting.value = true
        visibility = new IntersectionObserver(([entry]) => {
          if (entry && entry.intersectionRatio >= VISIBLE_RATIO) {
            isDropWaiting.value = false
            visibility?.disconnect()
          }
        }, { threshold: VISIBLE_RATIO })
        visibility.observe(element)
      }
      const handleAnimationEnd = (event: AnimationEvent) => {
        const isAnimating = element.getAnimations().some(animation => 'animationName' in animation && animation.playState !== 'finished')
        if (event.target === element && !isAnimating) {
          settleMove()
        }
      }
      element.addEventListener('animationend', handleAnimationEnd)

      const cleanup = draggable({
        element,
        getInitialData: () => ({
          type: KANBAN_CARD_TYPE,
          boardId: options.boardId,
          columnId: options.columnId,
          cardId: options.cardId,
        }) as Record<string, unknown>,
        onDragStart: () => {
          isDragging.value = true
          lastMovedCard.value = null
        },
        onDrop: () => {
          isDragging.value = false
        },
      })

      onCleanup(() => {
        cleanup()
        visibility?.disconnect()
        element.removeEventListener('animationend', handleAnimationEnd)
      })
    },
    { flush: 'post', immediate: true },
  )

  return { isDragging, isJustMoved, isDropWaiting }
}

interface UseDropTargetKanbanColumnOptions {
  element: Ref<HTMLElement | null>
  boardId: string
  columnId: string
  enabled?: Ref<boolean>
}

export function useDropTargetKanbanColumn(options: UseDropTargetKanbanColumnOptions) {
  const isDraggedOver = ref(false)
  const enabled = options.enabled ?? ref(true)

  watch(
    [options.element, enabled],
    ([element, isEnabled], _, onCleanup) => {
      if (!element || !isEnabled) {
        return
      }

      const cleanup = dropTargetForElements({
        element,
        canDrop: ({ source }) => {
          const data = source.data as unknown as KanbanCardData
          return data.type === KANBAN_CARD_TYPE && data.boardId === options.boardId
        },
        getData: () => ({ columnId: options.columnId }),
        onDragEnter: () => {
          isDraggedOver.value = true
        },
        onDragLeave: () => {
          isDraggedOver.value = false
        },
        onDrop: () => {
          isDraggedOver.value = false
        },
      })

      onCleanup(cleanup)
    },
    { flush: 'post', immediate: true },
  )

  return { isDraggedOver }
}

interface UseKanbanBoardAutoScrollOptions {
  element: Ref<HTMLElement | null>
}

export function useKanbanBoardAutoScroll(options: UseKanbanBoardAutoScrollOptions) {
  watch(
    options.element,
    (element, _, onCleanup) => {
      if (!element) {
        return
      }

      const cleanup = autoScrollForElements({ element })

      onCleanup(cleanup)
    },
    { flush: 'post', immediate: true },
  )
}

interface UseKanbanBoardMonitorOptions {
  boardId: string
  onDrop: (event: KanbanDropEvent) => void
}

export function useKanbanBoardMonitor(options: UseKanbanBoardMonitorOptions) {
  let cleanup: (() => void) | null = null

  onMounted(() => {
    cleanup = monitorForElements({
      canMonitor: ({ source }) => {
        const data = source.data as unknown as KanbanCardData
        return data.type === KANBAN_CARD_TYPE && data.boardId === options.boardId
      },
      onDrop: ({ source, location }) => {
        const destination = location.current.dropTargets[0]
        if (!destination) {
          return
        }

        const sourceData = source.data as unknown as KanbanCardData
        const targetColumnId = destination.data.columnId as string

        if (!targetColumnId) {
          return
        }

        options.onDrop({
          sourceColumnId: sourceData.columnId,
          targetColumnId,
          cardId: sourceData.cardId,
        })
      },
    })
  })

  onUnmounted(() => {
    cleanup?.()
  })
}
