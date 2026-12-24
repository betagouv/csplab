<script setup lang="ts">
import type { CspDropdownMenuProps } from '@/components/base/CspDropdownMenu/CspDropdownMenu.types'
import {
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuPortal,
  DropdownMenuRoot,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from 'reka-ui'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

withDefaults(defineProps<CspDropdownMenuProps>(), {
  align: 'start',
  side: 'top',
})

const emit = defineEmits<{
  closeAutoFocus: [event: Event]
}>()

const open = defineModel<boolean | undefined>('open')
</script>

<template>
  <DropdownMenuRoot
    :open="open"
    @update:open="value => open = value"
  >
    <DropdownMenuTrigger as-child>
      <slot name="trigger" />
    </DropdownMenuTrigger>

    <DropdownMenuPortal>
      <DropdownMenuContent
        class="csp-dropdown"
        :align="align"
        :side="side"
        :side-offset="sideOffset"
        :side-flip="sideFlip"
        @close-auto-focus="event => emit('closeAutoFocus', event)"
      >
        <template
          v-for="(section, sectionIndex) in sections"
          :key="sectionIndex"
        >
          <DropdownMenuSeparator
            v-if="sectionIndex > 0"
            class="csp-dropdown__separator"
          />

          <DropdownMenuItem
            v-for="item in section.items"
            :key="item.label"
            class="csp-dropdown__item"
            :class="{ 'csp-dropdown__item--destructive': item.destructive }"
            :disabled="item.disabled"
            @select="item.onSelect"
          >
            <CspIcon
              v-if="item.icon"
              class="csp-dropdown__item-icon"
              :name="item.icon"
            />
            {{ item.label }}
          </DropdownMenuItem>
        </template>
      </DropdownMenuContent>
    </DropdownMenuPortal>
  </DropdownMenuRoot>
</template>

<style lang="scss">
@use '@/styles/menu';

.csp-dropdown {
  min-width: 10rem;
  background-color: var(--background-overlap-grey);
  border-radius: var(--csp-overlap-radius);
  box-shadow:
    inset 0 0 0 1px var(--border-default-grey),
    var(--csp-overlap-shadow);
  padding: var(--csp-menu-padding);
  z-index: var(--csp-z-dropdown);
  outline: none;
  transform-origin: var(--reka-popper-transform-origin);

  @include menu.contour;

  &[data-state='open'] {
    animation: var(--csp-motion-overlap-enter);
  }

  &[data-state='closed'] {
    animation: var(--csp-motion-overlap-exit);
  }
}

.csp-dropdown__separator {
  @include menu.separator;
}

.csp-dropdown__item {
  @include menu.item;

  &[data-disabled] {
    .csp-dropdown__item-icon {
      color: var(--text-disabled-grey);
    }
  }
}

.csp-dropdown__item--destructive {
  color: var(--text-default-error);

  .csp-dropdown__item-icon {
    color: var(--text-default-error);
  }

  &[data-highlighted] {
    background-color: var(--background-default-grey-hover);
    color: var(--text-default-error);

    .csp-dropdown__item-icon {
      color: var(--text-default-error);
    }
  }
}

.csp-dropdown__item-icon {
  flex: 0 0 auto;
  width: 1rem;
  height: 1rem;
  color: var(--text-mention-grey);
}
</style>
