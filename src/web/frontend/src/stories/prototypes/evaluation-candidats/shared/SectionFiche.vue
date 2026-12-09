<script setup lang="ts">
// Une section de l'onglet « Évaluation », affichée selon `styleFiche` (Alice, 08/12/2026) :
// - sections : un titre et un trait de séparation ;
// - accordéon : d'après l'accordéon du DSFR (systeme-de-design.gouv.fr, composant Accordéon) : en-tête bouton bleu,
//   chevron à droite, fond bleu clair quand la section est ouverte, traits fins entre les sections. Toutes fermées au
//   départ. Le design system n'a pas d'accordéon (voir NOTES.md).
import { ref, useId } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { styleFiche } from './styleFiche'

// `fixe` : toujours affichée, même en accordéon (le Profil, Alice, 08/12/2026).
// `resume` : repris sur la ligne de la section quand elle est fermée (Alice, 08/12/2026).
defineProps<{ titre: string, fixe?: boolean, resume?: string }>()

const ouvert = ref(false)
const id = useId()
</script>

<template>
  <section
    v-if="styleFiche === 'sections' || fixe"
    class="section-fiche"
    :class="{ 'section-fiche--fixe': styleFiche === 'accordeon' }"
  >
    <div class="section-fiche__entete">
      <h3 class="section-fiche__titre">
        {{ titre }}
      </h3>
      <slot name="entete" />
    </div>
    <slot />
  </section>

  <section
    v-else
    class="accordeon"
  >
    <h3 class="accordeon__titre">
      <button
        :id="`${id}-bouton`"
        type="button"
        class="accordeon__bouton"
        :aria-expanded="ouvert"
        :aria-controls="`${id}-contenu`"
        @click="ouvert = !ouvert"
      >
        <span class="accordeon__libelle">{{ titre }}</span>
        <span
          v-if="resume && !ouvert"
          class="accordeon__resume"
        >{{ resume }}</span>
        <slot name="entete" />
        <CspIcon
          class="accordeon__chevron"
          name="ri:arrow-down-s-line"
        />
      </button>
    </h3>
    <div
      v-show="ouvert"
      :id="`${id}-contenu`"
      class="accordeon__contenu"
      role="region"
      :aria-labelledby="`${id}-bouton`"
    >
      <slot />
    </div>
  </section>
</template>

<style scoped lang="scss">
.section-fiche {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--border-default-grey);

  &:last-of-type {
    border-bottom: 0;
  }

  // Au-dessus des accordéons : leur premier trait sert de séparation.
  &--fixe {
    border-bottom: 0;
  }
}

.section-fiche__entete {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.section-fiche__titre {
  margin: 0;
  // Titres en bleu pour mieux les repérer (Alice, 09/12/2026).
  color: var(--text-title-blue-france);
  font-size: 1.125rem;
  line-height: 1.75rem;
}

.accordeon {
  border-top: 1px solid var(--border-default-grey);

  &:last-of-type {
    border-bottom: 1px solid var(--border-default-grey);
  }
}

.accordeon__titre {
  margin: 0;
  font-size: 1rem;
  font-weight: 500;
  line-height: 1.5rem;
}

.accordeon__bouton {
  display: flex;
  align-items: center;
  gap: 1rem;
  width: 100%;
  padding: 0.75rem 1rem;
  border: none;
  background: transparent;
  color: var(--text-action-high-blue-france);
  font: inherit;
  text-align: start;
  cursor: pointer;

  &:hover {
    background-color: var(--background-default-grey-hover);
  }

  &[aria-expanded='true'] {
    background-color: var(--background-open-blue-france);

    .accordeon__resume {
      color: var(--text-mention-grey);
      font-size: 0.875rem;
      font-weight: 400;
    }

    .accordeon__chevron {
      transform: rotate(180deg);
    }
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: -2px;
  }
}

.accordeon__libelle {
  flex: 1;
}

.accordeon__chevron {
  flex: 0 0 auto;
  width: 1.25rem;
  height: 1.25rem;
  transition: transform 0.2s;
}

.accordeon__contenu {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1rem 1rem 1.5rem;
}
</style>
