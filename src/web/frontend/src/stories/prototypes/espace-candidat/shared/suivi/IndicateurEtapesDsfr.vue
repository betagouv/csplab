<script setup lang="ts">
import type { StatutSuivi } from '../../data/suiviMock'
import { computed } from 'vue'
import { etatCandidature } from '../../data/suiviMock'

// Test (demande d'Alice, 19/12/2026) : l'« Indicateur d'étapes » du DSFR (fr-stepper) à la place
// de la carte d'état. La feuille de style DSFR n'est pas dans le dépôt (seuls ses jetons le sont) :
// la structure et le rendu du composant DSFR sont reproduits ici avec ces jetons.
const props = defineProps<{ statut: Exclude<StatutSuivi, 'sauvegardee'> }>()

// Retenu par Alice (19/12/2026) avec un fin contour, « État de la candidature » à la place de
// « Étape 2 sur 3 », et sans « Étape suivante ». Plus compact (Alice, 30/12/2026) : libellé et
// état sur une ligne, barre plus fine.
const etat = computed(() => etatCandidature(props.statut))
</script>

<template>
  <div class="stepper">
    <h2 class="stepper__titre">
      <span class="stepper__etat">État de la candidature :</span>
      {{ etat.etapes[etat.etape] }}
    </h2>
    <div
      class="stepper__etapes"
      role="img"
      :aria-label="`Étape ${etat.etape + 1} sur ${etat.etapes.length}`"
    >
      <span
        v-for="(nom, index) in etat.etapes"
        :key="nom"
        class="stepper__etape"
        :class="{ 'stepper__etape--faite': index <= etat.etape }"
      />
    </div>
  </div>
</template>

<style scoped lang="scss">
// Mesures de .fr-stepper (DSFR 1.x).
.stepper {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  padding: var(--csp-space-3) var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
}

.stepper__titre {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0 var(--csp-space-2);
  margin: 0;
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.stepper__etat {
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-regular);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.stepper__etapes {
  display: flex;
  gap: var(--csp-space-2);
}

.stepper__etape {
  flex: 1;
  height: 0.375rem;
  background-color: var(--background-contrast-grey);

  &--faite {
    background-color: var(--background-active-blue-france);
  }
}
</style>
