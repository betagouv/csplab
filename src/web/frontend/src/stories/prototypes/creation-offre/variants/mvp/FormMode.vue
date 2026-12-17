<script setup lang="ts">
import type { Offre } from './store'
import { computed, ref } from 'vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import { courrielValide, lienValide } from './aide'
import ChampSimple from './ChampSimple.vue'

const props = defineProps<{ offre: Offre }>()
const o = computed(() => props.offre)
const isPublished = computed(() => o.value.etat !== 'brouillon')

const MODES: { value: Offre['modeCandidature'], label: string, hint: string }[] = [
  { value: 'ats', label: 'Dans l\'ATS', hint: 'Les candidatures arrivent dans l\'ATS, où vous les suivez.' },
  { value: 'courriel', label: 'Par courriel', hint: 'Les candidats envoient leur candidature à l\'adresse de votre choix.' },
  { value: 'externe', label: 'Sur une autre plateforme', hint: 'Les candidats sont dirigés vers le site de votre choix.' },
]

const blurred = ref({
  email: Boolean(o.value.courrielCandidature),
  link: Boolean(o.value.urlCandidature),
})

const emailError = computed(() => (
  blurred.value.email && o.value.courrielCandidature?.trim() && !courrielValide(o.value.courrielCandidature)
    ? 'Saisissez une adresse complète, par exemple recrutement@exemple.gouv.fr.'
    : undefined
))

const linkError = computed(() => (
  blurred.value.link && o.value.urlCandidature?.trim() && !lienValide(o.value.urlCandidature)
    ? 'Saisissez un lien complet, qui commence par https://.'
    : undefined
))
</script>

<template>
  <div class="mode">
    <p
      v-if="isPublished"
      class="mode__locked"
    >
      Les candidats postulent {{ o.modeCandidature === 'courriel' ? 'par courriel' : 'sur une autre plateforme' }}. L'offre étant publiée, seule l'adresse de réception reste modifiable.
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
      control-width="wide"
      obligatoire
      :erreur="emailError"
    >
      <CspInput
        id="mode-courriel"
        v-model="o.courrielCandidature"
        label="Adresse électronique pour postuler"
        type="email"
        placeholder="Ex. : recrutement@exemple.gouv.fr"
        @blur="blurred.email = true"
      />
    </ChampSimple>
    <ChampSimple
      v-if="o.modeCandidature === 'externe'"
      label="Lien pour postuler"
      hint="La page de l'autre plateforme où les candidats déposent leur candidature"
      for-id="mode-lien"
      control-width="wide"
      obligatoire
      :erreur="linkError"
    >
      <CspInput
        id="mode-lien"
        v-model="o.urlCandidature"
        label="Lien pour postuler"
        type="url"
        placeholder="Ex. : https://recrutement.exemple.gouv.fr/offre"
        @blur="blurred.link = true"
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

.mode__locked {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
