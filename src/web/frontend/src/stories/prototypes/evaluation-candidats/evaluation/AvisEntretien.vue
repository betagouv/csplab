<script setup lang="ts">
// Avis d'entretien, dernière section de l'onglet « Évaluation » (Alice, 08/12/2026) ; le titre est celui de la section. Pas dans la colonne de droite du panneau : tous les organismes n'utiliseront pas l'évaluation, les colonnes du
// kanban peuvent leur suffire.
// Un bouton tant qu'il est vide, puis un champ long ; la conclusion alimente la colonne « Avis » de la grille.
/* eslint-disable no-restricted-imports -- proto : reprend les briques du panneau d'une candidature */
import type { Avis, Evaluation } from '../data/evaluations'
import type { CandidatureParams } from '@/api/params'
import { useQuery } from '@pinia/colada'
import { computed, nextTick, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { formatCandidatName } from '@/features/candidatures/format'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { evaluationDe, MENTION_CONSULTATION } from '../data/evaluations'
import AvisRapide from '../shared/AvisRapide.vue'

const props = defineProps<{ candidature: CandidatureParams }>()

const liste = useQuery(() => candidatureListeQuery({ organismeUuid: props.candidature.organismeUuid, recrutementUuid: props.candidature.recrutementUuid }))
const ligne = computed(() => liste.data.value?.results.find(c => c.uuid === props.candidature.candidatureUuid))
const evaluation = computed<Evaluation | undefined>(() => ligne.value && evaluationDe(ligne.value))

// Avis général en un clic, comme dans la grille (Alice, 09/12/2026).
const conclusion = computed({
  get: () => evaluation.value?.conclusion ?? null,
  set: (v: Avis | null) => {
    if (evaluation.value) {
      evaluation.value.conclusion = v
    }
  },
})
const argumentaire = computed({
  get: () => evaluation.value?.argumentaire ?? '',
  set: (v: string) => {
    if (evaluation.value) {
      evaluation.value.argumentaire = v
    }
  },
})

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
  <div
    v-if="evaluation"
    class="avis-entretien"
  >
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
    <div class="avis-entretien__general">
      <p
        class="avis-entretien__libelle"
        aria-hidden="true"
      >
        Avis général
      </p>
      <AvisRapide
        v-model="conclusion"
        v-model:argumentaire="argumentaire"
        legende="Avis général"
        :candidat="ligne ? formatCandidatName(ligne.candidat) : ''"
        detaille
      />
      <p class="avis-entretien__mention">
        <CspIcon
          name="ri:eye-off-line"
          :size="16"
          aria-hidden="true"
        />
        {{ MENTION_CONSULTATION }}
      </p>
    </div>
  </div>
</template>

<style scoped lang="scss">
.avis-entretien {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.avis-entretien__general {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.avis-entretien__libelle {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 700;
}

.avis-entretien__mention {
  display: flex;
  align-items: flex-start;
  gap: 0.375rem;
  margin: 0;
  color: var(--text-mention-grey);
  font-size: 0.75rem;
}

.avis-entretien__ajout {
  align-self: flex-start;
}
</style>
