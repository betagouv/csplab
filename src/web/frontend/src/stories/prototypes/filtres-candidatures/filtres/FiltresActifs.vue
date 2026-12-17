<script setup lang="ts">
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import { useFiltres } from './filtres'

// Filtres actifs sur une ligne fine, seulement quand il y en a. Un CspTag supprimable par filtre (et non par choix).
// Seul écart avec le composant existant : le fond gris au lieu du bleu (NOTES.md).
const { actifs, retirer, reset } = useFiltres()
</script>

<template>
  <div
    class="actifs"
    role="group"
    aria-label="Filtres actifs"
  >
    <CspTag
      v-for="f in actifs"
      :key="f.cle"
      class="actifs__tag"
      variant="dismissible"
      size="sm"
      :label="f.label"
      :title="f.complet"
      :dismiss-label="`Retirer le filtre ${f.complet}`"
      @dismiss="retirer(f.cle)"
    />
    <CspButton
      label="Réinitialiser"
      variant="tertiary-no-outline"
      size="sm"
      @click="reset"
    />
  </div>
</template>

<style scoped lang="scss">
.actifs {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1) var(--csp-space-2);
  margin-bottom: var(--csp-space-2);

  .actifs__tag {
    background-color: var(--background-contrast-grey);
    color: var(--text-label-grey);

    &:hover:not(:disabled) {
      background-color: var(--background-contrast-grey-hover);
    }

    &:active:not(:disabled) {
      background-color: var(--background-contrast-grey-active);
    }
  }
}
</style>
