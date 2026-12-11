<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import FormAnnonce from './FormAnnonce.vue'
import FormAutorisation from './FormAutorisation.vue'
import FormCandidature from './FormCandidature.vue'
import FormDiffusion from './FormDiffusion.vue'
import FormPublication from './FormPublication.vue'

// Les champs d'une étape, les mêmes dans le formulaire de création et dans un bloc de la page de l'offre.
defineProps<{ offre: Offre, partie: PartieOffre, verrouilleCandidature?: boolean }>()
</script>

<template>
  <FormCandidature
    v-if="partie === 'formulaire' || partie === 'documents'"
    :offre="offre"
    :partie="partie"
    :verrouille="verrouilleCandidature"
  />
  <FormPublication
    v-else-if="partie === 'publication'"
    :offre="offre"
  />
  <FormDiffusion
    v-else-if="partie === 'diffusion'"
    :offre="offre"
  />
  <!-- Variante 1 : étape « Informations internes » (Alice, 11/12/2026) -->
  <FormAutorisation
    v-else-if="partie === 'interne'"
    :offre="offre"
  />
  <!-- Variante 2 : le socle de l'annonce, puis le motif et les références du poste (Alice, 11/12/2026) -->
  <div
    v-else-if="partie === 'demande'"
    class="demande"
  >
    <FormAnnonce
      :offre="offre"
      partie="demande"
    />
    <FormAutorisation :offre="offre" />
  </div>
  <FormAnnonce
    v-else
    :offre="offre"
    :partie="partie"
  />
</template>

<style scoped lang="scss">
.demande {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-8);

  > :last-child {
    padding-top: var(--csp-space-6);
    border-top: 1px solid var(--border-default-grey);
  }
}
</style>
