<script setup lang="ts">
withDefaults(defineProps<{
  direction?: 'column' | 'row'
  narrow?: boolean
}>(), {
  direction: 'column',
  narrow: false,
})
</script>

<template>
  <div
    class="story-examples"
    :class="[`story-examples--${direction}`, { 'story-examples--narrow': narrow }]"
  >
    <slot />
  </div>
</template>

<style scoped lang="scss">
.story-examples {
  display: flex;
  gap: var(--story-examples-gap, var(--csp-space-6));
}

.story-examples--column {
  flex-direction: column;
}

.story-examples--row {
  flex-wrap: wrap;
  align-items: baseline;
}

.story-examples--narrow {
  max-width: 24rem;
}
</style>
