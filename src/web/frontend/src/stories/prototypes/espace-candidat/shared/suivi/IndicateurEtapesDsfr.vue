<script setup lang="ts">
import type { StatutSuivi } from '../../data/suiviMock'
import { computed } from 'vue'
import { etatCandidature } from '../../data/suiviMock'

// Test (demande d'Alice, 19/12/2026) : l'« Indicateur d'étapes » du DSFR (fr-stepper) à la place
// de la carte d'état. La feuille de style DSFR n'est pas dans le dépôt (seuls ses jetons le sont) :
// la structure et le rendu du composant DSFR sont reproduits ici avec ces jetons.
const props = defineProps<{ statut: Exclude<StatutSuivi, 'sauvegardee'> }>()

const etat = computed(() => etatCandidature(props.statut))
const suivante = computed(() => etat.value.etapes[etat.value.etape + 1])
</script>

<template>
  <div class="stepper">
    <h2 class="stepper__titre">
      <span class="stepper__etat">Étape {{ etat.etape + 1 }} sur {{ etat.etapes.length }}</span>
      {{ etat.etapes[etat.etape] }}
    </h2>
    <div
      class="stepper__etapes"
      aria-hidden="true"
    >
      <span
        v-for="(nom, index) in etat.etapes"
        :key="nom"
        class="stepper__etape"
        :class="{ 'stepper__etape--faite': index <= etat.etape }"
      />
    </div>
    <p
      v-if="suivante"
      class="stepper__details"
    >
      <strong>Étape suivante :</strong> {{ suivante }}
    </p>
  </div>
</template>

<style scoped lang="scss">
// Mesures de .fr-stepper (DSFR 1.x).
.stepper {
  display: flex;
  flex-direction: column;
}

.stepper__titre {
  display: flex;
  flex-direction: column;
  margin: 0 0 var(--csp-space-3);
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.stepper__etat {
  margin-bottom: var(--csp-space-1);
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-regular);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.stepper__etapes {
  display: flex;
  gap: var(--csp-space-2);
  margin-bottom: var(--csp-space-3);
}

.stepper__etape {
  flex: 1;
  height: 0.5rem;
  background-color: var(--background-contrast-grey);

  &--faite {
    background-color: var(--background-active-blue-france);
  }
}

.stepper__details {
  margin: 0;
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-mention-grey);

  strong {
    font-weight: var(--csp-font-weight-bold);
  }
}
</style>
