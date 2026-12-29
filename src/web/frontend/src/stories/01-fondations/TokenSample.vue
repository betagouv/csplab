<script setup lang="ts">
defineProps<{
  token: string
  property: 'background' | 'border-color' | 'box-shadow' | 'color' | 'font-size' | 'font-weight' | 'line-height' | 'width'
}>()
</script>

<template>
  <div
    class="token-sample"
    :class="[`token-sample--${property}`, { 'token-sample--inverted': token.includes('inverted') }]"
  >
    <div
      class="token-sample__value"
      :style="{ [property]: `var(${token})` }"
    >
      <slot />
    </div>
    <code class="token-sample__name">{{ token }}</code>
  </div>
</template>

<style scoped lang="scss">
.token-sample__value {
  margin-bottom: var(--csp-space-2);
}

.token-sample--background .token-sample__value {
  height: 3rem;
  border: 1px solid var(--border-default-grey);
}

.token-sample--border-color .token-sample__value {
  height: 3rem;
  border: 2px solid;
}

.token-sample--box-shadow {
  padding: var(--csp-space-6);
  background: var(--background-alt-grey);
}

.token-sample--box-shadow .token-sample__value {
  height: 5rem;
  margin-bottom: var(--csp-space-4);
  background: var(--background-default-grey);
}

.token-sample--color .token-sample__value {
  font-size: var(--csp-font-size-xl);
  font-weight: var(--csp-font-weight-medium);
}

.token-sample--width .token-sample__value {
  height: 1.25rem;
  background: var(--background-action-high-blue-france);
}

.token-sample--inverted .token-sample__value {
  background: var(--text-title-grey);
}

.token-sample__name {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
  overflow-wrap: anywhere;
}
</style>
