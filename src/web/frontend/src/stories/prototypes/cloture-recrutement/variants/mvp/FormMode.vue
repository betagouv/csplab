<script setup lang="ts">
import type { Offre } from './store'
import { computed, ref } from 'vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import { courrielValide, lienValide } from './aide'
import ChampSimple from './ChampSimple.vue'

// Étape « Mode de candidature », en tête du formulaire de candidature (Alice, 16/12/2026) : les candidats postulent dans
// l'ATS (par défaut), par courriel ou sur une autre plateforme. Pour ces deux derniers, l'adresse ou le lien est
// obligatoire. Une fois l'offre publiée, le mode ne change plus : seuls l'adresse ou le lien se corrigent.
const props = defineProps<{ offre: Offre }>()
const o = computed(() => props.offre)
const publiee = computed(() => o.value.etat !== 'brouillon')

const MODES: { value: Offre['modeCandidature'], label: string, hint: string }[] = [
  { value: 'ats', label: 'Dans l\'ATS', hint: 'Les candidatures arrivent dans l\'ATS, où vous les suivez.' },
  { value: 'courriel', label: 'Par courriel', hint: 'Les candidats envoient leur candidature à l\'adresse de votre choix.' },
  { value: 'externe', label: 'Sur une autre plateforme', hint: 'Les candidats sont dirigés vers le site de votre choix.' },
]

// Le format n'est contrôlé qu'en quittant le champ, pas pendant la saisie.
const quitte = ref({ courriel: Boolean(o.value.courrielCandidature), lien: Boolean(o.value.urlCandidature) })
const erreurCourriel = computed(() => (quitte.value.courriel && o.value.courrielCandidature?.trim() && !courrielValide(o.value.courrielCandidature) ? 'Saisissez une adresse complète, par exemple recrutement@exemple.gouv.fr.' : undefined))
const erreurLien = computed(() => (quitte.value.lien && o.value.urlCandidature?.trim() && !lienValide(o.value.urlCandidature) ? 'Saisissez un lien complet, qui commence par https://.' : undefined))
</script>

<template>
  <div class="mode">
    <p
      v-if="publiee"
      class="mode__fige"
    >
      Les candidats postulent {{ o.modeCandidature === 'courriel' ? 'par courriel' : 'sur une autre plateforme' }}. Ce choix ne peut plus changer : l'offre est déjà publiée.
    </p>
    <ChampSimple
      v-else
      label="Comment les candidats postulent-ils ?"
      cle="Mode de candidature"
      obligatoire
    >
      <CspRadioGroup
        v-model="o.modeCandidature"
        label="Comment les candidats postulent-ils ?"
        name="mode-candidature"
        :options="MODES"
      />
    </ChampSimple>
    <ChampSimple
      v-if="o.modeCandidature === 'courriel'"
      label="Adresse électronique pour postuler"
      hint="Visible des candidats dans l'annonce"
      for-id="mode-courriel"
      obligatoire
      :erreur="erreurCourriel"
    >
      <CspInput
        id="mode-courriel"
        v-model="o.courrielCandidature"
        type="email"
        placeholder="Ex. : recrutement@exemple.gouv.fr"
        @blur="quitte.courriel = true"
      />
    </ChampSimple>
    <ChampSimple
      v-if="o.modeCandidature === 'externe'"
      label="Lien pour postuler"
      hint="La page de l'autre plateforme où les candidats déposent leur candidature"
      for-id="mode-lien"
      obligatoire
      :erreur="erreurLien"
    >
      <CspInput
        id="mode-lien"
        v-model="o.urlCandidature"
        type="url"
        placeholder="Ex. : https://recrutement.exemple.gouv.fr/offre"
        @blur="quitte.lien = true"
      />
    </ChampSimple>
  </div>
</template>

<style scoped lang="scss">
.mode {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  max-width: 60rem;
}

.mode__fige {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
