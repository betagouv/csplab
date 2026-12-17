<script setup lang="ts">
defineProps<{
  id: string
}>()
</script>

<template>
  <div
    :id="id"
    class="csp-field-messages"
    aria-live="polite"
  >
    <slot />
  </div>
</template>

<style scoped lang="scss">
.csp-field-messages:not(:empty) {
  margin-top: var(--csp-field-messages-gap);
}
</style>
