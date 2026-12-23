<script setup lang="ts">
import {
  ToastPortal,
  ToastProvider,
  ToastViewport,
} from 'reka-ui'
import { onMounted, onUnmounted, useTemplateRef } from 'vue'

export interface CspToastProviderProps {
  label?: string
  duration?: number
  swipeDirection?: 'up' | 'right' | 'down' | 'left'
  disableSwipe?: boolean
}

withDefaults(defineProps<CspToastProviderProps>(), {
  label: 'Notification',
  duration: 3200,
  swipeDirection: 'right',
  disableSwipe: false,
})

const viewport = useTemplateRef<InstanceType<typeof ToastViewport>>('viewport')

// A modal drawer listens for focus events on the document to bring back any focus that leaves it.
function letFocusEnterViewport(event: FocusEvent): void {
  if (viewport.value?.$el.contains(event.relatedTarget)) {
    event.stopPropagation()
  }
}
onMounted(() => document.addEventListener('focusout', letFocusEnterViewport, { capture: true }))
onUnmounted(() => document.removeEventListener('focusout', letFocusEnterViewport, { capture: true }))
</script>

<template>
  <ToastProvider
    :label="label"
    :duration="duration"
    :disable-swipe="disableSwipe"
    :swipe-direction="swipeDirection"
  >
    <slot />

    <ToastPortal>
      <!-- A modal drawer hides the rest of the page from screen readers, except aria-live elements. -->
      <ToastViewport
        ref="viewport"
        class="csp-toast-viewport"
        aria-live="off"
        @focusin.stop
        @keydown.escape.self.stop
      />
    </ToastPortal>
  </ToastProvider>
</template>

<style lang="scss">
.csp-toast-viewport {
  position: fixed;
  top: var(--csp-space-4);
  right: var(--csp-space-4);
  z-index: var(--csp-z-toast);
  width: min(26rem, calc(100vw - (var(--csp-space-4) * 2)));
  max-width: 100vw;
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  list-style: none;
  outline: none;
  pointer-events: auto;
}
</style>
