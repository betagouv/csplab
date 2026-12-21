<script setup lang="ts">
// « Indicateur d'étapes » du DSFR (fr-stepper), version standard pour la candidature (Alice,
// 21/12/2026) : « Étape X sur N », nom de l'étape, barre, « Étape suivante ». La feuille de style
// DSFR n'est pas dans le dépôt : rendu reproduit avec ses jetons, comme IndicateurEtapesDsfr.vue.
const props = defineProps<{ etapes: string[], etape: number }>()
</script>

<template>
  <div class="etapes">
    <h2 class="etapes__titre">
      <span class="etapes__etat">Étape {{ props.etape + 1 }} sur {{ etapes.length }}</span>
      {{ etapes[etape] }}
    </h2>
    <div
      class="etapes__barre"
      aria-hidden="true"
    >
      <span
        v-for="(nom, index) in etapes"
        :key="nom"
        class="etapes__segment"
        :class="{ 'etapes__segment--fait': index <= etape }"
      />
    </div>
    <p
      v-if="etape < etapes.length - 1"
      class="etapes__suivante"
    >
      <span class="etapes__suivante-libelle">Étape suivante :</span> {{ etapes[etape + 1] }}
    </p>
  </div>
</template>

<style scoped lang="scss">
.etapes {
  display: flex;
  flex-direction: column;
}

.etapes__titre {
  display: flex;
  flex-direction: column;
  margin: 0 0 var(--csp-space-3);
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.etapes__etat {
  margin-bottom: var(--csp-space-1);
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-regular);
  color: var(--text-mention-grey);
}

.etapes__barre {
  display: flex;
  gap: var(--csp-space-2);
}

.etapes__segment {
  flex: 1;
  height: 0.375rem;
  background-color: var(--background-contrast-grey);

  &--fait {
    background-color: var(--background-active-blue-france);
  }
}

.etapes__suivante {
  margin: var(--csp-space-2) 0 0;
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-mention-grey);
}

.etapes__suivante-libelle {
  font-weight: var(--csp-font-weight-bold);
}
</style>
