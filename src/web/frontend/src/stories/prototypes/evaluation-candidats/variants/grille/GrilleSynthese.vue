<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : reprend les briques de l'écran des candidatures de l'application */
import type { LigneGrille } from './cellules'
// Variante A1 — Grille de synthèse : 3e affichage des candidatures, à côté de Kanban et Liste. Reprend la grille du
// ministère de la Culture : en-tête commune (remplie depuis l'offre), une ligne par candidat, 5 critères notés de 1 à 3
// directement dans le tableau, total coloré, tri par total (= classement proposé), puis validation du classement.
import type { CspColumnDef, CspTableSort } from '@/components/base/CspDataTable/table'
import { useQuery } from '@pinia/colada'
import { computed, markRaw, ref, useTemplateRef, watch } from 'vue'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { useCandidatureLinkFocus } from '@/features/candidatures/composables/useCandidatureLinkFocus'
import { provideCandidatureSequence } from '@/features/candidatures/composables/useCandidatureNavigation'
import { useCandidaturesFilters } from '@/features/candidatures/composables/useCandidaturesFilters'
import { publishCandidaturesToolbar } from '@/features/candidatures/composables/useCandidaturesToolbar'
import { formatCandidatName } from '@/features/candidatures/format'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { pluralize } from '@/utils/format'
import { BAREME, classementDe, criteres, CRITERES_COURTS, CRITERES_IDS, evaluationDe, placesDe, rangFinal, rouvrirClassement, total } from '../../data/evaluations'
import { dateLongue, db } from '../../variants/mvp/store'
import { referenceCsp } from '../../variants/mvp/suivi'
import { offreDe } from '../../vraie-app/donnees'
import { avisCell, CandidatCell, noteCell, preselection, PrioriteCell, rangFinalCell, statut, suiteEntretien, TotalCell } from './cellules'
import ValiderClassement from './ValiderClassement.vue'

const props = defineProps<{
  organismeUuid: string
  recrutementUuid: string
  candidatureUuid?: string
}>()

const liste = useQuery(() => candidatureListeQuery(props))
const filters = useCandidaturesFilters()
const showSkeleton = useMinimumPending(liste.isPending)

const offre = computed(() => offreDe(props.recrutementUuid))
const libelles = computed(() => criteres(props.recrutementUuid))
const classement = computed(() => classementDe(props.recrutementUuid))

// Lignes : candidature + évaluation, rang calculé sur le total (ex aequo au même rang).
// Lignes : candidature + évaluation. Le rang est calculé sur tout le recrutement (le même que sur les cartes du
// kanban), pas seulement sur les lignes affichées par la recherche ou les filtres.
const lignes = computed<LigneGrille[]>(() => {
  const toutes = liste.data.value?.results ?? []
  const places = placesDe(toutes)
  return filters.filterCandidatures(toutes).map((c) => {
    const evaluation = evaluationDe(c)
    return { ...c, evaluation, total: total(evaluation), rang: places.get(c.uuid)?.rang ?? null }
  })
})

const tri = ref<CspTableSort | null>({ id: 'total', desc: true })
// Classement validé : tri par rang final ; sinon par total.
watch(classement, c => (tri.value = c ? { id: 'rang_final', desc: false } : { id: 'total', desc: true }), { immediate: true })
const validation = ref(false)
const remontees = computed(() => Object.keys(classement.value?.motifs ?? {}).length)
const page = ref(1)
const table = useTemplateRef('table')
provideCandidatureSequence(() => table.value?.sortedRowIds ?? [])
useCandidatureLinkFocus()

publishCandidaturesToolbar(() => ({
  count: liste.error.value ? '' : `${lignes.value.length} ${pluralize(lignes.value.length, 'candidature')}`,
  pending: showSkeleton.value,
}))

const verrouille = () => Boolean(classement.value)

const COLONNES = computed<CspColumnDef<LigneGrille>[]>(() => [
  ...(classement.value
    ? [{
        id: 'rang_final',
        header: 'Rang final',
        sortable: true,
        align: 'center' as const,
        width: '5rem',
        wrapHeader: true,
        accessor: (r: LigneGrille) => rangFinal(props.recrutementUuid, r.uuid) ?? 999,
        cellComponent: markRaw(rangFinalCell(uuid => classement.value?.motifs[uuid], uuid => rangFinal(props.recrutementUuid, uuid))),
      }]
    : []),
  { id: 'rang', header: classement.value ? 'Rang notes' : 'Rang', sortable: true, wrapHeader: true, align: 'center', width: '4rem', accessor: r => r.rang ?? undefined },
  { id: 'candidat', header: 'Candidat', minWidth: '10rem', accessor: r => formatCandidatName(r.candidat), cellComponent: markRaw(CandidatCell) },
  { id: 'total', header: 'Total', sortable: true, align: 'center', width: '7rem', accessor: r => r.total ?? -1, cellComponent: markRaw(TotalCell) },
  ...CRITERES_IDS.map(id => ({
    id,
    header: id.startsWith('competence') ? libelles.value[id] : CRITERES_COURTS[id as keyof typeof CRITERES_COURTS],
    wrapHeader: true,
    width: '7.5rem',
    minWidth: '7.5rem',
    cellComponent: markRaw(noteCell(id, () => libelles.value[id], verrouille)),
  })),
  { id: 'outils', header: 'Autres outils', wrapHeader: true, width: '8rem', cellComponent: markRaw(avisCell('outils')) },
  { id: 'priorite', header: 'Priorité de mutation', wrapHeader: true, width: '7rem', cellComponent: markRaw(PrioriteCell) },
  { id: 'preselection', header: 'Suite de la présélection', wrapHeader: true, minWidth: '9rem', accessor: preselection },
  { id: 'entretien', header: 'Suite de l\'entretien', wrapHeader: true, minWidth: '8rem', accessor: suiteEntretien },
  { id: 'conclusion', header: 'Avis', wrapHeader: true, width: '8rem', cellComponent: markRaw(avisCell('conclusion')) },
  { id: 'statut', header: 'Statut', minWidth: '12rem', wrapHeader: true, accessor: statut },
  { id: 'position', header: 'Position actuelle', minWidth: '12rem', wrapHeader: true, accessor: r => r.evaluation.profil.position },
  { id: 'experience_annees', header: 'Années d\'expérience', sortable: true, align: 'center', width: '7rem', wrapHeader: true, accessor: r => r.evaluation.profil.anneesExperience },
])

// Candidats prioritaires (priorité légale de mutation) sans entretien prévu : ils doivent être reçus.
const prioritairesSansEntretien = computed(() => lignes.value.filter(l => l.evaluation.prioritesMutation.length && !l.evaluation.dateEntretien && l.etape.categorie !== 'REFUS'))

const nonEvalues = computed(() => lignes.value.filter(l => l.total === null).length)

const entete = computed(() => {
  const o = offre.value
  if (!o) {
    return []
  }
  return [
    { label: 'Service recruteur', valeur: o.service ?? '—' },
    { label: 'Autorité d\'emploi', valeur: db.organisme.nom },
    { label: 'Intitulé du poste', valeur: o.titre },
    { label: 'Référence CSP', valeur: referenceCsp(o) },
    { label: 'Publication', valeur: o.dateDebut ? `Du ${dateLongue(o.dateDebut)} au ${dateLongue(o.dateFin)}` : '—' },
    { label: 'Responsables', valeur: (o.responsables ?? []).join(', ') || '—' },
  ]
})

const valideLe = computed(() => classement.value && new Date(classement.value.le).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }))
</script>

<template>
  <div class="grille">
    <section
      class="grille__entete"
      aria-label="En-tête de la grille"
    >
      <dl class="grille__infos">
        <div
          v-for="i in entete"
          :key="i.label"
        >
          <dt>{{ i.label }}</dt>
          <dd>{{ i.valeur }}</dd>
        </div>
      </dl>
      <div class="grille__classement">
        <template v-if="classement">
          <p class="grille__valide">
            <CspIcon
              name="ri:checkbox-circle-fill"
              aria-hidden="true"
            />
            Classement validé par {{ classement.par }} le {{ valideLe }}
          </p>
          <p
            v-if="remontees"
            class="grille__aide"
          >
            {{ remontees }} candidat{{ remontees > 1 ? 's' : '' }} remonté{{ remontees > 1 ? 's' : '' }} au-dessus du rang des notes
          </p>
          <CspButton
            label="Rouvrir le classement"
            variant="tertiary"
            size="sm"
            @click="rouvrirClassement(recrutementUuid)"
          />
        </template>
        <template v-else>
          <p class="grille__aide">
            {{ nonEvalues ? `${nonEvalues} ${pluralize(nonEvalues, 'candidature')} à évaluer` : 'Toutes les candidatures sont évaluées' }}
          </p>
          <CspButton
            label="Valider le classement"
            icon="ri:check-line"
            is-icon-left
            size="sm"
            @click="validation = true"
          />
        </template>
      </div>
    </section>

    <CspCallout
      v-if="prioritairesSansEntretien.length"
      variant="warning"
      title="Priorité légale de mutation"
    >
      <template #description>
        {{ prioritairesSansEntretien.map(l => formatCandidatName(l.candidat)).join(', ') }}
        {{ prioritairesSansEntretien.length > 1 ? 'bénéficient' : 'bénéficie' }} d'une priorité légale de mutation et
        {{ prioritairesSansEntretien.length > 1 ? 'doivent' : 'doit' }} être reçu{{ prioritairesSansEntretien.length > 1 ? 's' : '' }} en entretien.
      </template>
    </CspCallout>

    <p class="grille__aide">
      Barème :
      <template
        v-for="(b, i) in BAREME"
        :key="b.value"
      >
        <strong>{{ b.value }}</strong> {{ b.label.toLowerCase() }}{{ i < BAREME.length - 1 ? ' · ' : '' }}
      </template>
      <template v-if="classement">
        — Notes figées tant que le classement est validé.
      </template>
    </p>

    <CspAsyncSection
      :pending="showSkeleton"
      :error="liste.error.value"
      loading-label="Chargement des candidatures"
      error-title="Une erreur est survenue lors du chargement des candidatures."
    >
      <div class="grille__tableau">
        <CspDataTable
          ref="table"
          v-model:sort="tri"
          v-model:page="page"
          :rows="lignes"
          :columns="COLONNES"
          :row-key="row => row.uuid"
          :current-id="props.candidatureUuid"
          caption="Grille de synthèse des candidatures"
          empty-label="Aucune candidature"
          size="sm"
          :page-size="50"
        />
      </div>
    </CspAsyncSection>
  </div>

  <ValiderClassement
    v-model:open="validation"
    :recrutement-uuid="recrutementUuid"
    :candidatures="liste.data.value?.results ?? []"
  />
  <router-view />
</template>

<style scoped lang="scss">
.grille {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  min-width: 0;
}

.grille__entete {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem 2rem;
  padding: 1rem 1.25rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.25rem;
  background: var(--background-alt-grey);
}

.grille__infos {
  display: grid;
  flex: 1 1 36rem;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem 1.5rem;
  margin: 0;

  dt {
    color: var(--text-mention-grey);
    font-size: 0.75rem;
  }

  dd {
    margin: 0;
    font-size: 0.875rem;
    font-weight: 500;
  }
}

.grille__classement {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.5rem;
}

.grille__valide {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  margin: 0;
  color: var(--text-default-success);
  font-size: 0.875rem;
  font-weight: 500;
}

.grille__aide {
  margin: 0;
  color: var(--text-mention-grey);
  font-size: 0.875rem;
}

.grille__tableau {
  overflow-x: auto;
}

:deep(.grille-candidat) {
  font-weight: 600;
  color: var(--text-title-grey);
  text-decoration: none;

  &:hover {
    text-decoration: underline;
  }
}

:deep(.grille-rang-final) {
  display: inline-flex;
  align-items: center;
  gap: 0.125rem;
  color: var(--text-title-grey);
}

:deep(.grille-vide) {
  color: var(--text-mention-grey);
}
</style>
