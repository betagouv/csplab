<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : reprend les briques de l'écran des candidatures de l'application */
import type { Avis, CritereId, Evaluation } from '../data/evaluations'
// Onglet « Évaluation » du panneau d'une candidature, en sections titrées (Alice, 08/12/2026) : profil, avis sur la
// candidature (5 critères notés de 1 à 3, autres outils ; la date d'entretien vient du changement d'étape), priorité légale (sélection multiple).
// L'avis d'entretien est la dernière section (`AvisEntretien.vue`). Tout s'enregistre au fil de la saisie.
import type { CandidatureParams } from '@/api/params'
import { useQuery } from '@pinia/colada'
import { computed } from 'vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { BAREME, criteres, CRITERES_IDS, evaluationDe, nbNotes, PRIORITES_MUTATION, total } from '../data/evaluations'
import NoteCritere from '../shared/NoteCritere.vue'
import SectionFiche from '../shared/SectionFiche.vue'
import SelecteurMultiple from '../shared/SelecteurMultiple.vue'
import { styleFiche } from '../shared/styleFiche'
import TotalNote from '../shared/TotalNote.vue'
import AvisEntretien from './AvisEntretien.vue'

const props = defineProps<{ candidature: CandidatureParams }>()

const liste = useQuery(() => candidatureListeQuery({ organismeUuid: props.candidature.organismeUuid, recrutementUuid: props.candidature.recrutementUuid }))
const ligne = computed(() => liste.data.value?.results.find(c => c.uuid === props.candidature.candidatureUuid))
const evaluation = computed<Evaluation | undefined>(() => ligne.value && evaluationDe(ligne.value))
const libelles = computed(() => criteres(props.candidature.recrutementUuid))

// Autres outils : « concluant », pour ne pas confondre avec l'avis du manager (Alice, 08/12/2026).
const OUTILS: { value: Avis | 'aucun', label: string }[] = [
  { value: 'aucun', label: 'Non renseigné' },
  { value: 'favorable', label: 'Concluant' },
  { value: 'non_favorable', label: 'Non concluant' },
]

function avis(cle: 'outils') {
  return computed({
    get: () => evaluation.value?.[cle] ?? 'aucun',
    set: (v: Avis | 'aucun') => {
      if (evaluation.value) {
        evaluation.value[cle] = v === 'aucun' ? null : v
      }
    },
  })
}
const outils = avis('outils')

// Résumés des sections fermées de l'accordéon (Alice, 08/12/2026).
const resumePriorite = computed(() => {
  const n = evaluation.value?.prioritesMutation.length ?? 0
  return n ? `${n} priorité${n > 1 ? 's' : ''}` : 'Aucune priorité'
})
const LIBELLES_AVIS = { favorable: 'Favorable', non_favorable: 'Non favorable' } as const
const resumeAvis = computed(() => {
  const c = evaluation.value?.conclusion
  return c ? LIBELLES_AVIS[c] : 'Non renseigné'
})

const OPTIONS_PRIORITE = PRIORITES_MUTATION.map(p => ({ value: p, label: p }))

function note(id: CritereId) {
  return computed({
    get: () => evaluation.value?.notes[id],
    set: (v) => {
      if (evaluation.value) {
        evaluation.value.notes[id] = v
      }
    },
  })
}
const notes = Object.fromEntries(CRITERES_IDS.map(id => [id, note(id)])) as Record<CritereId, ReturnType<typeof note>>

const statut = computed(() => {
  const p = evaluation.value?.profil
  if (!p) {
    return ''
  }
  return p.statut === 'titulaire' ? `Titulaire — ${p.corps}` : 'Contractuel(le)'
})
</script>

<template>
  <div
    v-if="evaluation"
    class="fiche-evaluation"
    :class="{ 'fiche-evaluation--accordeon': styleFiche === 'accordeon' }"
  >
    <CspCallout
      v-if="evaluation.prioritesMutation.length && !evaluation.dateEntretien"
      variant="warning"
      :title="evaluation.prioritesMutation.length > 1 ? 'Priorités légales de mutation' : 'Priorité légale de mutation'"
      :description="`${evaluation.prioritesMutation.join(', ')} : ce candidat doit être reçu en entretien.`"
    />

    <SectionFiche
      titre="Profil"
      fixe
    >
      <dl class="fiche-evaluation__profil">
        <div>
          <dt>Statut</dt>
          <dd>{{ statut }}</dd>
        </div>
        <div>
          <dt>Catégorie</dt>
          <dd>{{ evaluation.profil.categorie }}</dd>
        </div>
        <div>
          <dt>Position actuelle</dt>
          <dd>{{ evaluation.profil.position }}</dd>
        </div>
        <div>
          <dt>Expérience</dt>
          <dd>{{ evaluation.profil.anneesExperience }} ans</dd>
        </div>
      </dl>
    </SectionFiche>

    <SectionFiche titre="Avis sur la candidature">
      <template #entete>
        <TotalNote
          :total="total(evaluation)"
          :notes="nbNotes(evaluation)"
        />
      </template>
      <p class="fiche-evaluation__aide">
        Notez chaque critère au regard des exigences du poste :
        <template
          v-for="(b, i) in BAREME"
          :key="b.value"
        >
          <strong>{{ b.value }}</strong> {{ b.label.toLowerCase() }}{{ i < BAREME.length - 1 ? ', ' : '.' }}
        </template>
      </p>
      <ul class="fiche-evaluation__criteres">
        <li
          v-for="id in CRITERES_IDS"
          :key="id"
        >
          <span>
            <span
              v-if="id.startsWith('competence')"
              class="fiche-evaluation__famille"
            >Compétence</span>
            {{ libelles[id] }}
          </span>
          <NoteCritere
            v-model="notes[id].value"
            :legende="libelles[id]"
          />
        </li>
      </ul>
      <CspSegmentedControl
        v-model="outils"
        :options="OUTILS"
        legend="Autres outils d'aide à la décision (mise en situation, tests, références, CREP…)"
        size="sm"
      />
    </SectionFiche>

    <SectionFiche
      titre="Priorité légale"
      :resume="resumePriorite"
    >
      <SelecteurMultiple
        v-model="evaluation.prioritesMutation"
        :options="OPTIONS_PRIORITE"
        label="Priorités légales de mutation"
        hint="Un candidat prioritaire doit être reçu en entretien."
        placeholder="Aucune"
      />
    </SectionFiche>

    <SectionFiche
      titre="Avis d'entretien"
      :resume="resumeAvis"
    >
      <AvisEntretien :candidature="candidature" />
    </SectionFiche>

    <p
      v-if="evaluation.modifieePar"
      class="fiche-evaluation__aide"
    >
      Dernière modification par {{ evaluation.modifieePar }}.
    </p>
  </div>
</template>

<style scoped lang="scss">
.fiche-evaluation {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding-block: 1rem;
}

// Accordéon : les sections se suivent sans espace, séparées par un trait (comme dans le DSFR).
.fiche-evaluation--accordeon {
  gap: 0;

  > :not(section) {
    margin-block: 1rem;
  }
}

.fiche-evaluation__ajout {
  align-self: flex-start;
}

.fiche-evaluation__aide {
  margin: 0;
  color: var(--text-mention-grey);
  font-size: 0.875rem;
}

.fiche-evaluation__profil {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem 1.5rem;
  margin: 0;

  dt {
    color: var(--text-mention-grey);
    font-size: 0.75rem;
  }

  dd {
    margin: 0;
    font-size: 0.875rem;
  }
}

.fiche-evaluation__criteres {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;

  li {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.5rem 0;
    border-bottom: 1px solid var(--border-default-grey);
    font-size: 0.875rem;
  }
}

.fiche-evaluation__famille {
  display: block;
  color: var(--text-mention-grey);
  font-size: 0.75rem;
}
</style>
