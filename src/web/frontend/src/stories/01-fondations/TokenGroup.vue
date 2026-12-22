<script setup lang="ts">
defineProps<{
  title: string
}>()
</script>

<template>
  <section>
    <h3 class="token-group__title">
      {{ title }}
    </h3>
    <div class="token-group__samples">
      <slot />
    </div>
  </section>
</template>

<style scoped lang="scss">
.token-group__title {
  margin-bottom: var(--csp-space-4);
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.token-group__samples {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 18rem), 1fr));
  align-items: end;
  gap: var(--csp-space-6);
}
</style>
