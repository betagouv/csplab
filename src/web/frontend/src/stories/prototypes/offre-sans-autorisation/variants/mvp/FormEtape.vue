<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import FormAnnonce from './FormAnnonce.vue'
import FormCandidature from './FormCandidature.vue'
import FormDiffusion from './FormDiffusion.vue'
import FormMode from './FormMode.vue'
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
  <FormMode
    v-else-if="partie === 'mode'"
    :offre="offre"
  />
  <FormPublication
    v-else-if="partie === 'publication'"
    :offre="offre"
  />
  <FormDiffusion
    v-else-if="partie === 'diffusion'"
    :offre="offre"
  />
  <FormAnnonce
    v-else
    :offre="offre"
    :partie="partie"
  />
</template>
