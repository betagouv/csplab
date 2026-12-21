<script setup lang="ts">
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'

defineProps<{
  canReset: boolean
}>()

const emit = defineEmits<{
  apply: []
  reset: []
}>()

const open = defineModel<boolean>('open', { required: true })
</script>

<template>
  <CspDrawer
    v-model:open="open"
    title="Filtres"
  >
    <div class="csp-filters-drawer">
      <slot />
    </div>

    <template #footer>
      <CspButton
        class="csp-filters-drawer__action"
        label="Réinitialiser"
        variant="tertiary"
        icon="ri:refresh-line"
        is-icon-left
        :disabled="!canReset"
        @click="emit('reset')"
      />
      <CspButton
        class="csp-filters-drawer__action"
        label="Appliquer les filtres"
        @click="emit('apply')"
      />
    </template>
  </CspDrawer>
</template>

<style scoped lang="scss">
.csp-filters-drawer {
  display: flex;
  flex-direction: column;
  gap: var(--csp-drawer-body-gap);
}

.csp-filters-drawer__action {
  flex: 1;
}
</style>
