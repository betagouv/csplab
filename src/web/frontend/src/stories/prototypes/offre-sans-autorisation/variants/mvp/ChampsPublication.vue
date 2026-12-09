<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import { manquesDates } from './aide'
import ChampDate from './ChampDate.vue'
import ChampSimple from './ChampSimple.vue'
import { aujourdhui, dateLongue, plusMois, plusUnMois } from './store'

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
      :hint="o.urgence ? 'Recrutement urgent : au moins 15 jours · le dernier jour est inclus' : 'Au moins un mois après aujourd\'hui · le dernier jour est inclus'"
      obligatoire
    >
      <!-- Raccourcis de durée (retours tests, 09/12/2026) -->
      <div class="durees">
        <span class="durees__label">Durée :</span>
        <CspButton
          v-for="n in [1, 2, 3]"
          :key="n"
          :label="`${n} mois`"
          :variant="o.dateFin === plusMois(aujourdhui(), n) ? 'primary' : 'tertiary'"
          size="sm"
          @click="o.dateFin = plusMois(aujourdhui(), n)"
        />
      </div>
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
      En ligne jusqu'au {{ dateLongue(o.dateFin) }} inclus.
      C'est aussi la date limite de candidature : l'offre sera retirée automatiquement ce jour-là. Vous pourrez la prolonger.
    </p>
    <CspCheckbox
      v-model="o.urgence"
      label="Recrutement urgent : publier moins d'un mois (article D311-2)"
    />
    <!-- Délai annoncé quand la case est cochée (retours tests, 09/12/2026) -->
    <p
      v-if="o.urgence"
      class="mention mention--urgence"
    >
      L'offre peut alors rester en ligne 15 jours au minimum, au lieu d'un mois.
    </p>
  </div>
</template>

<style scoped lang="scss">
.champs {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.durees {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
  margin-bottom: var(--csp-space-2);
}

.durees__label {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.mention--urgence {
  margin-top: calc(-1 * var(--csp-space-2));
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-info);
}

.mention {
  margin: calc(-1 * var(--csp-space-2)) 0 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
