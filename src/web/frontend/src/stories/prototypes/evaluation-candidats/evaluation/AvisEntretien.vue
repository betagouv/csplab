<script setup lang="ts">
// Avis d'entretien, en haut de la colonne de droite du panneau d'une candidature (Alice, 08/12/2026) : la personne
// qui évalue le retrouve à tout moment, quel que soit l'onglet ouvert (CV, Évaluation, Documents, Notes).
// Un bouton tant qu'il est vide, puis un champ long ; la conclusion alimente la colonne « Avis » de la grille.
/* eslint-disable no-restricted-imports -- proto : reprend les briques du panneau d'une candidature */
import type { Avis, Evaluation } from '../data/evaluations'
import type { CandidatureParams } from '@/api/params'
import { useQuery } from '@pinia/colada'
import { computed, nextTick, ref, useId, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import CandidatureAsideTitle from '@/features/candidatures/components/CandidatureAsideTitle.vue'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { evaluationDe } from '../data/evaluations'

const props = defineProps<{ candidature: CandidatureParams }>()

const liste = useQuery(() => candidatureListeQuery({ organismeUuid: props.candidature.organismeUuid, recrutementUuid: props.candidature.recrutementUuid }))
const ligne = computed(() => liste.data.value?.results.find(c => c.uuid === props.candidature.candidatureUuid))
const evaluation = computed<Evaluation | undefined>(() => ligne.value && evaluationDe(ligne.value))

const AVIS: { value: Avis | 'aucun', label: string }[] = [
  { value: 'aucun', label: 'Non renseigné' },
  { value: 'favorable', label: 'Favorable' },
  { value: 'non_favorable', label: 'Non favorable' },
]
const conclusion = computed({
  get: () => evaluation.value?.conclusion ?? 'aucun',
  set: (v: Avis | 'aucun') => {
    if (evaluation.value) {
      evaluation.value.conclusion = v === 'aucun' ? null : v
    }
  },
})

const titreId = useId()
const ajout = ref(false)
watch(() => props.candidature.candidatureUuid, () => {
  ajout.value = false
})
const champ = ref<InstanceType<typeof CspTextarea> | null>(null)
async function ajouter() {
  ajout.value = true
  await nextTick()
  ;(champ.value?.$el as HTMLElement | undefined)?.querySelector('textarea')?.focus()
}
</script>

<template>
  <section
    v-if="evaluation"
    class="avis-entretien"
    :aria-labelledby="titreId"
  >
    <CandidatureAsideTitle :id="titreId">
      Avis d'entretien
    </CandidatureAsideTitle>
    <CspTextarea
      v-if="evaluation.observations || ajout"
      ref="champ"
      v-model="evaluation.observations"
      aria-label="Avis d'entretien"
      :rows="6"
    />
    <CspButton
      v-else
      class="avis-entretien__ajout"
      label="Ajouter un avis d'entretien"
      icon="ri:add-line"
      is-icon-left
      variant="secondary"
      size="sm"
      @click="ajouter"
    />
    <!-- Boutons radio les uns sous les autres : le sélecteur segmenté ne tient pas dans la colonne de droite. -->
    <CspRadioGroup
      v-model="conclusion"
      :options="AVIS"
      label="Conclusion de l'entretien"
      size="sm"
    />
  </section>
</template>

<style scoped lang="scss">
.avis-entretien {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.avis-entretien__ajout {
  align-self: flex-start;
}
</style>
