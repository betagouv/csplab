<script setup lang="ts">
// Avis d'entretien, 1er bloc de l'onglet « Évaluation » (Alice, 08/12/2026) : la personne qui évalue le trouve tout de
// suite. Pas dans la colonne de droite du panneau : tous les organismes n'utiliseront pas l'évaluation, les colonnes du
// kanban peuvent leur suffire.
// Un bouton tant qu'il est vide, puis un champ long ; la conclusion alimente la colonne « Avis » de la grille.
/* eslint-disable no-restricted-imports -- proto : reprend les briques du panneau d'une candidature */
import type { Avis, Evaluation } from '../data/evaluations'
import type { CandidatureParams } from '@/api/params'
import { useQuery } from '@pinia/colada'
import { computed, nextTick, ref, useId, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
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
    <h3
      :id="titreId"
      class="avis-entretien__titre"
    >
      Avis d'entretien
    </h3>
    <CspTextarea
      v-if="evaluation.observations || ajout"
      ref="champ"
      v-model="evaluation.observations"
      aria-label="Avis d'entretien"
      :rows="8"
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
    <CspSegmentedControl
      v-model="conclusion"
      :options="AVIS"
      legend="Conclusion de l'entretien"
      size="sm"
    />
  </section>
</template>

<style scoped lang="scss">
.avis-entretien {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.avis-entretien__titre {
  margin: 0;
  font-size: 1rem;
  line-height: 1.5rem;
}

.avis-entretien__ajout {
  align-self: flex-start;
}
</style>
