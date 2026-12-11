<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { placementSocle } from './etapes'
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
  <!-- Variante 1 : le motif et les références du poste à la fin du cadre du recrutement, sans étape à part
       (Alice, 11/12/2026). -->
  <div
    v-else-if="partie === 'cadre' && placementSocle.valeur === 'sur_place'"
    class="demande"
  >
    <FormAnnonce
      :offre="offre"
      partie="cadre"
    />
    <section
      class="interne"
      aria-labelledby="cadre-interne"
    >
      <h3
        id="cadre-interne"
        class="interne__titre"
      >
        <CspIcon
          name="ri:lock-line"
          :size="16"
        /> Informations internes
      </h3>
      <p class="interne__aide">
        Jamais publiées. Elles servent aux valideurs pour autoriser le recrutement.
      </p>
      <FormAutorisation :offre="offre" />
    </section>
  </div>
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
.interne__titre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: 1.25rem;
}

.interne__aide {
  margin: var(--csp-space-1) 0 var(--csp-space-5);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
