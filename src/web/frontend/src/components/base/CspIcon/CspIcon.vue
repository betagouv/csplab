<script setup lang="ts">
import { Icon as IconifyIcon } from '@iconify/vue'

interface CspIconProps {
  name: string
  size?: number | string
}

withDefaults(defineProps<CspIconProps>(), {
  size: 16,
})
</script>

<template>
  <IconifyIcon
    class="csp-icon"
    :icon="name"
    :width="size"
    :height="size"
    aria-hidden="true"
  />
</template>

<style scoped lang="scss">
// High contrast mode keeps the colours of an SVG: the icon takes the colour of its text
@media (forced-colors: active) {
  .csp-icon {
    color: inherit !important;
  }
}
</style>
