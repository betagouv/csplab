<script setup lang="ts">
defineProps<{
  label: string
}>()
</script>

<template>
  <div class="story-example">
    <p class="story-example__label">
      {{ label }}
    </p>
    <slot />
  </div>
</template>

<style scoped lang="scss">
.story-example {
  --story-examples-gap: var(--csp-space-3);
}

.story-example__label {
  margin-bottom: var(--csp-space-2);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
