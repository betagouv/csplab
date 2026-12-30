<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Menu du bas sur téléphone (Alice, 30/12/2026) : suivi des opportunités, recherche d'offres,
// recherches sauvegardées et « Mon espace » (carte d'identité, outils de carrière, liens de
// service), l'équivalent de la colonne de gauche sur ordinateur. L'en-tête reste au-dessus.
export type EntreeMenuBas = 'suivi' | 'recherche' | 'alertes' | 'espace'

defineProps<{ actif: EntreeMenuBas }>()
const emit = defineEmits<{ aller: [entree: EntreeMenuBas] }>()

const entrees: { id: EntreeMenuBas, label: string, icon: string }[] = [
  { id: 'suivi', label: 'Suivi des opportunités', icon: 'ri:briefcase-line' },
  { id: 'recherche', label: 'Rechercher des offres', icon: 'ri:search-line' },
  { id: 'alertes', label: 'Recherches sauvegardées', icon: 'ri:notification-3-line' },
  { id: 'espace', label: 'Mon espace', icon: 'ri:account-circle-line' },
]
</script>

<template>
  <nav
    class="menu-bas"
    aria-label="Menu de l’espace candidat"
  >
    <button
      v-for="entree in entrees"
      :key="entree.id"
      type="button"
      class="menu-bas__entree"
      :class="{ 'menu-bas__entree--active': entree.id === actif }"
      :aria-label="entree.label"
      :aria-current="entree.id === actif ? 'page' : undefined"
      @click="emit('aller', entree.id)"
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
