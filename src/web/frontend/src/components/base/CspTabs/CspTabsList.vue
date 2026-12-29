<script setup lang="ts">
import type { CspTabItem } from './CspTabs.vue'
import { injectTabsRootContext, TabsList, TabsTrigger } from 'reka-ui'
import { onMounted, useTemplateRef, watch } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

const props = defineProps<{
  tabs: CspTabItem[]
}>()

const root = injectTabsRootContext()
const list = useTemplateRef<InstanceType<typeof TabsList>>('list')

function showTab(tab: Element): void {
  const row: HTMLElement = list.value?.$el
  const rowBox = row.getBoundingClientRect()
  const tabBox = tab.getBoundingClientRect()
  row.scrollLeft += Math.max(0, tabBox.right - rowBox.right) + Math.min(0, tabBox.left - rowBox.left)
}

async function showCurrentTab(): Promise<void> {
  await document.fonts.ready
  const row: HTMLElement | undefined = list.value?.$el
  const tab = row?.querySelector(':focus') ?? row?.querySelector('[data-state="active"]')
  if (tab) {
    showTab(tab)
  }
}

onMounted(showCurrentTab)
watch([root.modelValue, () => props.tabs], showCurrentTab, { flush: 'post' })
</script>

<template>
  <TabsList
    ref="list"
    class="csp-tabs__list"
    @focusin="showTab($event.target)"
  >
    <TabsTrigger
      v-for="tab in tabs"
      :key="tab.value"
      :value="tab.value"
      :disabled="tab.disabled"
      class="csp-tabs__trigger"
    >
      <CspIcon
        v-if="tab.icon"
        :name="tab.icon"
        class="csp-tabs__icon"
      />
      {{ tab.label }}
      <template v-if="tab.indicator">
        <span
          class="csp-tabs__indicator"
          aria-hidden="true"
        />
        <span class="sr-only">{{ tab.indicator }}</span>
      </template>
    </TabsTrigger>
  </TabsList>
</template>

<style scoped lang="scss">
@use '@/styles/forced-colors';

.csp-tabs__list {
  --csp-tabs-trigger-padding-inline: var(--csp-space-4);

  display: flex;
  gap: var(--csp-space-1, 0.25rem);
  // Aligns the trigger labels with content inset by --csp-tabs-content-padding-inline
  padding-inline: max(0px, var(--csp-tabs-content-padding-inline, 0px) - var(--csp-tabs-trigger-padding-inline));
  overflow-x: auto;
  scrollbar-width: thin;
  border-bottom: 1px solid var(--csp-divider-color);

  &[data-orientation='vertical'] {
    flex-direction: column;
    padding-inline: 0;
    border-bottom: none;
    border-right: 1px solid var(--csp-divider-color);
  }
}

.csp-tabs__trigger {
  --csp-tabs-trigger-line-color: transparent;

  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  white-space: nowrap;
  gap: 0.5rem;
  padding: var(--csp-space-3) var(--csp-tabs-trigger-padding-inline);
  font-size: 0.875rem;
  font-weight: var(--csp-font-weight-medium);
  line-height: 1.25;
  color: var(--text-action-high-grey);
  background: transparent;
  border: none;
  border-bottom: 2px solid var(--csp-tabs-trigger-line-color);
  cursor: pointer;
  transition: background-color var(--csp-motion-duration-state);

  &:hover:not([data-disabled]) {
    background-color: var(--background-default-grey-hover);
  }

  &:active:not([data-disabled]) {
    background-color: var(--background-default-grey-active);
  }

  &[data-state='active'] {
    --csp-tabs-trigger-line-color: var(--border-action-high-blue-france);

    color: var(--text-action-high-blue-france);
  }

  &[data-disabled] {
    color: var(--text-disabled-grey);
    cursor: not-allowed;
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: -2px;
  }

  &[data-orientation='vertical'] {
    justify-content: flex-start;
    border-bottom: none;
    border-right: 2px solid var(--csp-tabs-trigger-line-color);
  }
}

.csp-tabs__indicator {
  width: 0.5rem;
  height: 0.5rem;
  flex-shrink: 0;
  border-radius: 50%;
  background-color: var(--background-action-high-blue-france);

  @include forced-colors.fill;
}

.csp-tabs__icon {
  width: 1.125em;
  height: 1.125em;
  flex-shrink: 0;
}

// High contrast mode shows transparent borders
@media (forced-colors: active) {
  .csp-tabs__trigger {
    --csp-tabs-trigger-line-color: Canvas;
  }

  .csp-tabs__trigger[data-state='active'] {
    --csp-tabs-trigger-line-color: Highlight;
  }
}
</style>
