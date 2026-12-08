<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : reprend les briques de l'écran des candidatures de l'application */
import type { Avis, CritereId, Evaluation } from '../data/evaluations'
// Onglet « Évaluation » du panneau d'une candidature : la fiche individuelle de la grille du ministère de la Culture,
// en deux temps. Présélection sur dossier (profil statutaire, 5 critères notés de 1 à 3, autres outils, priorité
// légale de mutation), puis entretien (champs libres et conclusion). Tout s'enregistre au fil de la saisie.
import type { CandidatureParams } from '@/api/params'
import { useQuery } from '@pinia/colada'
import { computed } from 'vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspCheckboxGroup from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { BAREME, criteres, CRITERES_IDS, evaluationDe, nbNotes, PRIORITES_MUTATION, total, VECTEURS } from '../data/evaluations'
import NoteCritere from '../shared/NoteCritere.vue'
import TotalNote from '../shared/TotalNote.vue'

const props = defineProps<{ candidature: CandidatureParams }>()

const liste = useQuery(() => candidatureListeQuery({ organismeUuid: props.candidature.organismeUuid, recrutementUuid: props.candidature.recrutementUuid }))
const ligne = computed(() => liste.data.value?.results.find(c => c.uuid === props.candidature.candidatureUuid))
const evaluation = computed<Evaluation | undefined>(() => ligne.value && evaluationDe(ligne.value))
const libelles = computed(() => criteres(props.candidature.recrutementUuid))

const AVIS: { value: Avis | 'aucun', label: string }[] = [
  { value: 'aucun', label: 'Non renseigné' },
  { value: 'favorable', label: 'Favorable' },
  { value: 'non_favorable', label: 'Non favorable' },
]
// Autres outils : « concluant », pour ne pas confondre avec l'avis du manager (Alice, 08/12/2026).
const OUTILS: typeof AVIS = [
  { value: 'aucun', label: 'Non renseigné' },
  { value: 'favorable', label: 'Concluant' },
  { value: 'non_favorable', label: 'Non concluant' },
]

function avis(cle: 'outils' | 'conclusion') {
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
const conclusion = avis('conclusion')

const OPTIONS_PRIORITE = PRIORITES_MUTATION.map(p => ({ value: p, label: p }))
const OPTIONS_VECTEUR = VECTEURS.map(v => ({ value: v, label: v }))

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

function dateLisible(iso: string): string {
  return iso ? new Date(`${iso}T12:00:00`).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' }) : ''
}
</script>

<template>
  <div
    v-if="evaluation"
    class="fiche-evaluation"
  >
    <CspCallout
      v-if="evaluation.prioritesMutation.length && !evaluation.dateEntretien"
      variant="warning"
      :title="evaluation.prioritesMutation.length > 1 ? 'Priorités légales de mutation' : 'Priorité légale de mutation'"
      :description="`${evaluation.prioritesMutation.join(', ')} : ce candidat doit être reçu en entretien.`"
    />

    <section class="fiche-evaluation__section">
      <h3 class="fiche-evaluation__titre">
        Profil
      </h3>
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
    </section>

    <section class="fiche-evaluation__section">
      <div class="fiche-evaluation__entete">
        <h3 class="fiche-evaluation__titre">
          Présélection sur dossier
        </h3>
        <TotalNote
          :total="total(evaluation)"
          :notes="nbNotes(evaluation)"
        />
      </div>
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
      <div>
        <CspCheckboxGroup
          v-model="evaluation.prioritesMutation"
          :options="OPTIONS_PRIORITE"
          label="Priorités légales de mutation (cumulables)"
          size="sm"
        />
        <p class="fiche-evaluation__aide">
          Un candidat prioritaire doit être reçu en entretien.
        </p>
      </div>
      <CspInput
        v-model="evaluation.dateEntretien"
        label="Sélectionné pour un entretien le"
        hint="Format : AAAA-MM-JJ. Vide si la candidature n'est pas retenue à la présélection."
      />
    </section>

    <section class="fiche-evaluation__section">
      <div class="fiche-evaluation__entete">
        <h3 class="fiche-evaluation__titre">
          Entretien
        </h3>
        <span
          v-if="evaluation.dateEntretien"
          class="fiche-evaluation__aide"
        >{{ dateLisible(evaluation.dateEntretien) }}, conduit par {{ evaluation.entretienConduitPar || '—' }}</span>
      </div>
      <template v-if="evaluation.dateEntretien">
        <CspTextarea
          v-model="evaluation.motivation"
          label="Motivation pour le poste"
          :rows="3"
        />
        <CspInput
          v-model="evaluation.remuneration"
          label="Rémunération attendue"
        />
        <CspSelect
          v-model="evaluation.vecteur"
          :options="OPTIONS_VECTEUR"
          label="Comment le candidat a connu l'offre"
          placeholder="Choisir"
        />
        <CspTextarea
          v-model="evaluation.observations"
          label="Observations complémentaires"
          :rows="3"
        />
        <CspSegmentedControl
          v-model="conclusion"
          :options="AVIS"
          legend="Conclusion de l'entretien"
          size="sm"
        />
      </template>
      <p
        v-else
        class="fiche-evaluation__aide"
      >
        Pas encore d'entretien prévu.
      </p>
    </section>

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

.fiche-evaluation__section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--border-default-grey);

  &:last-of-type {
    border-bottom: 0;
  }
}

.fiche-evaluation__entete {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.fiche-evaluation__titre {
  margin: 0;
  font-size: 1.125rem;
  line-height: 1.75rem;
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
