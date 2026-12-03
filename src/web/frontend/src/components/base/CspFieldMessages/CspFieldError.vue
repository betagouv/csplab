<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
</script>

<template>
  <p class="csp-field-error">
    <CspIcon
      name="ri:error-warning-fill"
      :size="14"
    />
    <slot />
  </p>
</template>

<style scoped lang="scss">
.csp-field-error {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  margin: 0;
  color: var(--text-default-error);
  font-size: var(--csp-font-size-xs);
}
</style>
