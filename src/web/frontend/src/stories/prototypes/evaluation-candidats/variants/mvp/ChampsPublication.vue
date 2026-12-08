<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import { manquesDates } from './aide'
import ChampDate from './ChampDate.vue'
import ChampSimple from './ChampSimple.vue'
import { aujourdhui, dateLongue, plusUnMois } from './store'

// Publication (doc PO) : l'offre est mise en ligne le jour où on publie (pas de programmation). Date de fin de
// publication, qui vaut date limite de candidature (au moins un mois, sauf urgence). Saisie dans la
// partie 3 du formulaire (Alice, 03/12/2026 ; avant : sur la page récapitulative, retirée). La multidiffusion n'est pas annoncée (retour PO, F11).
const props = defineProps<{ offre: Offre }>()
const o = computed(() => props.offre)
if (!o.value.dateFin) {
  o.value.dateFin = plusUnMois(aujourdhui())
}
const erreur = computed(() => manquesDates(o.value)[0])
</script>

<template>
  <div class="champs">
    <!-- Étoile rouge « obligatoire », comme les autres champs du formulaire (Alice, 03/12/2026) -->
    <ChampSimple
      label="Date de fin de publication"
      hint="Au moins un mois après aujourd'hui"
      obligatoire
    >
      <ChampDate
        v-model="o.dateFin"
        label="Date de fin de publication"
        :error="Boolean(erreur)"
        :error-message="erreur"
      />
    </ChampSimple>
    <p
      v-if="o.dateFin"
      class="mention"
    >
      En ligne jusqu'au {{ dateLongue(o.dateFin) }}.
      C'est aussi la date limite de candidature : l'offre sera retirée automatiquement ce jour-là. Vous pourrez la prolonger.
    </p>
    <CspCheckbox
      v-model="o.urgence"
      label="Recrutement urgent : publier moins d'un mois (article D311-2)"
    />
  </div>
</template>

<style scoped lang="scss">
.champs {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.mention {
  margin: calc(-1 * var(--csp-space-2)) 0 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
