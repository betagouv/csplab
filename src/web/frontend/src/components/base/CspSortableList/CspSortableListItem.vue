<script setup lang="ts" generic="T">
import { computed, ref } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { SORTABLE_ITEM_TYPE, useDraggableElement } from '@/composables/dnd/useDraggableElement'
import { useDropTargetElement } from '@/composables/dnd/useDropTargetElement'

interface Props {
  item: T
  itemId: string
  index: number
  listId: string
  draggable?: boolean
  disabled?: boolean
  variant?: 'default' | 'alt'
  showPosition?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  draggable: true,
  disabled: false,
  variant: 'default',
  showPosition: false,
})

const itemRef = ref<HTMLElement | null>(null)
const handleRef = ref<HTMLElement | null>(null)

const isInteractionEnabled = computed(() => !props.disabled)
const isDraggable = computed(() => props.draggable && isInteractionEnabled.value)

function getItemData() {
  return {
    type: SORTABLE_ITEM_TYPE,
    listId: props.listId,
    itemId: props.itemId,
    index: props.index,
  }
}

const { isDragging } = useDraggableElement({
  element: itemRef,
  dragHandle: handleRef,
  enabled: isDraggable,
  getInitialData: getItemData,
})

const { isDraggedOver, sourceIndex } = useDropTargetElement({
  element: itemRef,
  enabled: isDraggable,
  canDrop: source => source.type === SORTABLE_ITEM_TYPE && source.listId === props.listId && source.itemId !== props.itemId,
  getData: () => getItemData(),
})

const isSourceBeforeMe = computed(() => sourceIndex.value !== null && sourceIndex.value < props.index)
const isSourceAfterMe = computed(() => sourceIndex.value !== null && sourceIndex.value > props.index)

const showTopIndicator = computed(() => isDraggedOver.value && isSourceAfterMe.value)
const showBottomIndicator = computed(() => isDraggedOver.value && isSourceBeforeMe.value)

const closestEdge = computed(() => {
  if (showTopIndicator.value) {
    return 'top'
  }
  if (showBottomIndicator.value) {
    return 'bottom'
  }
  return null
})

function setHandleRef(element: Element | null) {
  handleRef.value = element as HTMLElement | null
}
</script>

<template>
  <li
    ref="itemRef"
    class="csp-sortable-list-item"
    :class="[
      `csp-sortable-list-item--${variant}`,
      {
        'csp-sortable-list-item--dragging': isDragging,
        'csp-sortable-list-item--static': !isDraggable,
        'csp-sortable-list-item--drag-over': isDraggedOver,
      },
    ]"
  >
    <div
      v-if="showTopIndicator"
      class="csp-sortable-list-item__indicator csp-sortable-list-item__indicator--top"
    />

    <span
      v-if="isDraggable"
      :ref="(el) => setHandleRef(el as Element | null)"
      class="csp-sortable-list-item__handle"
    >
      <CspIcon
        name="ri:draggable"
        :size="16"
      />
    </span>
    <span
      v-else
      class="csp-sortable-list-item__handle-spacer"
      aria-hidden="true"
    />

    <div class="csp-sortable-list-item__content">
      <span
        v-if="showPosition"
        class="csp-sortable-list-item__position"
      >
        {{ index + 1 }}
      </span>

      <slot
        :item="item"
        :index="props.index"
        :is-dragging="isDragging"
        :is-dragged-over="isDraggedOver"
        :closest-edge="closestEdge"
        :set-handle-ref="setHandleRef"
        :is-draggable="isDraggable"
      />

      <div
        v-if="$slots.actions"
        class="csp-sortable-list-item__actions"
      >
        <slot name="actions" />
      </div>
    </div>

    <div
      v-if="showBottomIndicator"
      class="csp-sortable-list-item__indicator csp-sortable-list-item__indicator--bottom"
    />
  </li>
</template>

<style scoped lang="scss">
@use '@/styles/forced-colors';

.csp-sortable-list-item {
  --sortable-list-item-shadow: var(--csp-raised-shadow);

  position: relative;
  display: flex;
  align-items: center;
  gap: var(--sortable-list-handle-gap);
  list-style: none;
}

/* the handle is the part one grabs: hovering the handle gives the whole item the hover shadow */
.csp-sortable-list-item:where(:has(.csp-sortable-list-item__handle:hover)) {
  --sortable-list-item-shadow: var(--csp-raised-shadow-hover);
}

.csp-sortable-list-item--dragging {
  --sortable-list-item-shadow: var(--csp-raised-shadow-drag);

  opacity: var(--csp-raised-opacity-drag);
}

.csp-sortable-list-item__handle,
.csp-sortable-list-item__handle-spacer {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  width: var(--sortable-list-handle-size);
}

.csp-sortable-list-item__handle {
  cursor: grab;
  color: var(--text-mention-grey);

  &:active {
    cursor: grabbing;
  }
}

.csp-sortable-list-item__content {
  display: flex;
  flex: 1;
  align-items: center;
  gap: var(--csp-space-3);
  padding: var(--csp-space-3) var(--csp-space-4);
  border-radius: var(--csp-raised-radius);
  box-shadow:
    var(--sortable-list-item-shadow),
    inset 0 0 0 1px var(--csp-raised-border-color);
  transition: box-shadow var(--csp-motion-duration-state);
  background-color: var(--csp-raised-background);
  color: var(--text-default-grey);
  font-weight: var(--csp-font-weight-medium);

  @include forced-colors.contour;
}

.csp-sortable-list-item--static {
  --sortable-list-item-shadow: 0 0 transparent;
}

.csp-sortable-list-item--alt .csp-sortable-list-item__content {
  background-color: var(--background-alt-grey);
}

.csp-sortable-list-item__position {
  flex-shrink: 0;
  width: 3rem;
  text-align: center;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-medium);
  color: var(--text-mention-grey);
}

.csp-sortable-list-item__actions {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: var(--csp-space-3);
  margin-left: auto;
}

.csp-sortable-list-item__indicator {
  position: absolute;
  left: calc(1rem + var(--csp-space-2));
  right: 0;
  height: 2px;
  background: var(--background-action-high-blue-france);
  pointer-events: none;

  @include forced-colors.fill;

  &::before {
    content: '';
    position: absolute;
    left: -4px;
    top: 50%;
    transform: translateY(-50%);
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--background-action-high-blue-france);

    @include forced-colors.fill;
  }
}

.csp-sortable-list-item__indicator--top {
  top: calc(-1 * var(--csp-space-1));
}

.csp-sortable-list-item__indicator--bottom {
  bottom: calc(-1 * var(--csp-space-1));
}
</style>
