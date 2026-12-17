<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Même carte que l'encart « À faire » de « Mes offres d'emploi » (prototype offre-sans-autorisation).
defineProps<{ total: number }>()
const emit = defineEmits<{ choisir: [] }>()
</script>

<template>
  <button
    v-if="total > 0"
    type="button"
    class="encart"
    @click="emit('choisir')"
  >
    <CspIcon
      name="ri:mail-unread-line"
      :size="20"
      class="encart__icone"
    />
    <span class="encart__titre">
      Vous avez {{ total }} {{ total > 1 ? 'conversations non lues' : 'conversation non lue' }}
    </span>
    <CspIcon
      name="ri:arrow-right-line"
      :size="16"
      class="encart__fleche"
    />
  </button>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.encart {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  width: 100%;
  padding: var(--csp-space-3) var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
  border-left: 4px solid var(--border-plain-blue-france);
  background: var(--background-default-grey);
  font: inherit;
  font-size: var(--csp-font-size-sm);
  text-align: left;
  color: var(--text-title-grey);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.encart__icone {
  flex-shrink: 0;
  color: var(--text-action-high-blue-france);
}

.encart__titre {
  flex: 1;
  font-weight: var(--csp-font-weight-bold);
}

.encart__fleche {
  flex-shrink: 0;
  color: var(--text-mention-grey);
}

@include bp.from(bp.$md) {
  .encart {
    max-width: 28rem;
  }
}
</style>
