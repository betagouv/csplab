<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// « Offres » vient du commentaire Figma du 18 novembre (« ajouter offres dans le menu du bas »).
const entrees = [
  { label: 'Mes candidatures', icon: 'ri:briefcase-fill', active: true },
  { label: 'Offres', icon: 'ri:article-line', active: false },
  { label: 'Mes offres sauvegardées', icon: 'ri:thumb-up-line', active: false },
  { label: 'Mon alerte emploi', icon: 'ri:notification-3-line', active: false },
  { label: 'Mon compte', icon: 'ri:account-circle-line', active: false },
]
</script>

<template>
  <nav
    class="menu-bas"
    aria-label="Menu de l’espace candidat"
  >
    <button
      v-for="entree in entrees"
      :key="entree.label"
      type="button"
      class="menu-bas__entree"
      :class="{ 'menu-bas__entree--active': entree.active }"
      :aria-label="entree.label"
      :aria-current="entree.active ? 'page' : undefined"
    >
      <CspIcon
        :name="entree.icon"
        :size="24"
      />
    </button>
  </nav>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.menu-bas {
  position: fixed;
  bottom: var(--csp-space-4);
  left: 50%;
  z-index: var(--csp-z-sticky);
  display: flex;
  gap: var(--csp-space-4);
  padding: var(--csp-space-4) var(--csp-space-8);
  border-radius: 0.5rem;
  background-color: color-mix(in srgb, var(--background-default-grey) 90%, transparent);
  backdrop-filter: blur(2px);
  transform: translateX(-50%);
}

.menu-bas__entree {
  display: flex;
  padding: calc(var(--csp-space-2) - 1px);
  border: 1px solid transparent;
  border-radius: 0.5rem;
  background: none;
  color: var(--text-default-grey);
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.menu-bas__entree--active {
  border-color: var(--background-action-low-blue-france-active);
  background-color: var(--background-action-low-blue-france);
  color: var(--text-action-high-blue-france);
}

@include bp.from(bp.$md) {
  .menu-bas {
    display: none;
  }
}
</style>
