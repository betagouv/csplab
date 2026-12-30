<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Rubrique d'offre (Alice, 30/12/2026, « mobile first ») : sur téléphone, un accordéon fermé
// (`repliable`) ; sur ordinateur, une section ouverte avec son titre. Utilisée par la page offre
// et l'onglet Offre de la candidature.
withDefaults(defineProps<{ titre: string, repliable?: boolean, niveau?: 'h2' | 'h3' }>(), { niveau: 'h3' })
</script>

<template>
  <details
    v-if="repliable"
    class="section-repliable"
  >
    <summary class="section-repliable__titre">
      <component :is="niveau">
        {{ titre }}
      </component>
      <CspIcon
        name="ri:arrow-down-s-line"
        :size="20"
        class="section-repliable__chevron"
      />
    </summary>
    <div class="section-repliable__contenu">
      <slot />
    </div>
  </details>
  <section
    v-else
    class="section-ouverte"
  >
    <component
      :is="niveau"
      class="section-ouverte__titre"
    >
      {{ titre }}
    </component>
    <slot />
  </section>
</template>

<style scoped lang="scss">
.section-repliable {
  border-bottom: 1px solid var(--border-default-grey);

  &:first-of-type {
    border-top: 1px solid var(--border-default-grey);
  }
}

.section-repliable__titre {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-3);
  padding: var(--csp-space-3) 0;
  list-style: none;
  cursor: pointer;

  &::-webkit-details-marker {
    display: none;
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }

  h2,
  h3 {
    margin: 0;
    font-size: var(--csp-font-size-md);
    font-weight: var(--csp-font-weight-bold);
    line-height: 1.5rem;
    color: var(--text-title-grey);
  }
}

.section-repliable__chevron {
  flex-shrink: 0;
  color: var(--text-action-high-blue-france);
  transition: transform 0.15s ease;
}

.section-repliable[open] .section-repliable__chevron {
  transform: rotate(180deg);
}

.section-repliable__contenu {
  padding-bottom: var(--csp-space-4);
}

.section-ouverte__titre {
  margin: var(--csp-space-5) 0 var(--csp-space-2);
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}
</style>
