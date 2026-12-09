<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : reprend les briques de l'écran des candidatures de l'application */
import type { LigneGrille } from './cellules'
// Variante A1 — Grille de synthèse : 3e affichage des candidatures, à côté de Kanban et Liste. Reprend la grille du
// ministère de la Culture : en-tête commune (remplie depuis l'offre), une ligne par candidat, 5 critères notés de 1 à 3
// directement dans le tableau, total coloré, tri par total (= classement proposé), puis circuit de validation : l'équipe
// envoie le classement, la personne qui valide (lecture seule) valide ou demande un changement d'ordre.
import type { CspColumnDef, CspTableSort } from '@/components/base/CspDataTable/table'
import { useQuery } from '@pinia/colada'
import { computed, markRaw, ref, useTemplateRef, watch } from 'vue'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { useCandidatureLinkFocus } from '@/features/candidatures/composables/useCandidatureLinkFocus'
import { provideCandidatureSequence } from '@/features/candidatures/composables/useCandidatureNavigation'
import { useCandidaturesFilters } from '@/features/candidatures/composables/useCandidaturesFilters'
import { publishCandidaturesToolbar } from '@/features/candidatures/composables/useCandidaturesToolbar'
import { formatCandidatName } from '@/features/candidatures/format'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { pluralize } from '@/utils/format'
import { BAREME, classementDe, criteres, CRITERES_COURTS, CRITERES_IDS, deplacerRang, derniereReponse, evaluationDe, ordrePropose, placesDe, rangFinal, repondreClassement, total, VALIDEURS } from '../../data/evaluations'
import { roleGrille } from '../../shared/role'
import { dateLongue, db } from '../../variants/mvp/store'
import { referenceCsp } from '../../variants/mvp/suivi'
import { offreDe } from '../../vraie-app/donnees'
import { avisCell, CandidatCell, conclusionCell, noteCell, PrioriteCell, rangFinalCell, rangProposeCell, TotalCell } from './cellules'
import DemanderChangement from './DemanderChangement.vue'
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
const etat = computed(() => classement.value?.etat)
// Classement envoyé (en vérification ou validé) : rang proposé ou final dans la grille. Changement demandé : la grille
// revient à l'équipe, sans rang final.
const envoye = computed(() => etat.value === 'en_verification' || etat.value === 'valide')
const reponse = computed(() => derniereReponse(classement.value))
const valideur = computed(() => roleGrille.value === 'valideur')
const ROLES = [{ value: 'equipe', label: 'Équipe de recrutement' }, { value: 'valideur', label: 'Personne qui valide' }]
const demandeChangement = ref(false)

// Lignes : candidature + évaluation, rang calculé sur le total (ex aequo au même rang).
// Lignes : candidature + évaluation. Le rang est calculé sur tout le recrutement (le même que sur les cartes du
// kanban), pas seulement sur les lignes affichées par la recherche ou les filtres.
const propose = computed(() => ordrePropose(props.recrutementUuid, liste.data.value?.results ?? []))
function rangPropose(uuid: string): number | null {
  const i = propose.value.indexOf(uuid)
  return i < 0 ? null : i + 1
}

const lignes = computed<LigneGrille[]>(() => {
  const toutes = liste.data.value?.results ?? []
  const places = placesDe(toutes)
  return filters.filterCandidatures(toutes).map((c) => {
    const evaluation = evaluationDe(c)
    return { ...c, evaluation, total: total(evaluation), rang: places.get(c.uuid)?.rang ?? null, rangPropose: rangPropose(c.uuid) }
  })
})

const tri = ref<CspTableSort | null>({ id: 'total', desc: true })
// Classement validé : tri par rang final ; sinon par total.
// Tri par rang : final ou proposé une fois envoyé, proposé (ajustable à la main) avant.
watch(envoye, e => (tri.value = e ? { id: 'rang_final', desc: false } : { id: 'rang_propose', desc: false }), { immediate: true })

function deplacer(uuid: string, delta: -1 | 1) {
  deplacerRang(props.recrutementUuid, liste.data.value?.results ?? [], uuid, delta)
}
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

// Notes figées pour la personne qui valide (lecture seule) et tant que le classement est envoyé.
const verrouille = () => valideur.value || envoye.value

const COLONNES = computed<CspColumnDef<LigneGrille>[]>(() => [
  ...(envoye.value
    ? [{
        id: 'rang_final',
        header: etat.value === 'valide' ? 'Rang final' : 'Rang proposé',
        sortable: true,
        align: 'center' as const,
        width: '5rem',
        wrapHeader: true,
        accessor: (r: LigneGrille) => rangFinal(props.recrutementUuid, r.uuid) ?? 999,
        cellComponent: markRaw(rangFinalCell(uuid => classement.value?.motifs[uuid], uuid => rangFinal(props.recrutementUuid, uuid))),
      }]
    : [{
        id: 'rang_propose',
        header: 'Rang proposé',
        sortable: true,
        align: 'center' as const,
        width: '5.5rem',
        wrapHeader: true,
        accessor: (r: LigneGrille) => r.rangPropose ?? 999,
        cellComponent: markRaw(rangProposeCell(rangPropose, () => propose.value.length, deplacer, verrouille)),
      }]),
  { id: 'rang', header: 'Rang notes', sortable: true, wrapHeader: true, align: 'center', width: '4rem', accessor: r => r.rang ?? undefined },
  { id: 'candidat', header: 'Candidat', minWidth: '10rem', accessor: r => formatCandidatName(r.candidat), cellComponent: markRaw(CandidatCell) },
  { id: 'total', header: 'Total', sortable: true, align: 'center', width: '6.25rem', accessor: r => r.total ?? -1, cellComponent: markRaw(TotalCell) },
  ...CRITERES_IDS.map(id => ({
    id,
    header: id.startsWith('competence') ? libelles.value[id] : CRITERES_COURTS[id as keyof typeof CRITERES_COURTS],
    wrapHeader: true,
    width: '6.75rem',
    minWidth: '6.75rem',
    cellComponent: markRaw(noteCell(id, () => libelles.value[id], verrouille)),
  })),
  { id: 'outils', header: 'Autres outils', wrapHeader: true, width: '6.5rem', cellComponent: markRaw(avisCell('outils')) },
  // Colonnes calées sur la fiche d'évaluation (Alice, 08/12/2026) ; rien de ce qui existe déjà ailleurs (étape du
  // kanban, profil du dossier).
  { id: 'priorite', header: 'Priorité légale', wrapHeader: true, width: '7rem', cellComponent: markRaw(PrioriteCell) },
  { id: 'conclusion', header: 'Avis d\'entretien', wrapHeader: true, width: '6rem', cellComponent: markRaw(conclusionCell(verrouille)) },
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

function dateDe(iso: string): string {
  return new Date(iso).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' })
}
</script>

<template>
  <div class="grille">
    <div class="grille__demo">
      <CspSegmentedControl
        v-model="roleGrille"
        :options="ROLES"
        legend="Démo — voir la grille en tant que"
        size="sm"
      />
    </div>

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
        <!-- Classement validé : le recrutement est terminé. -->
        <template v-if="etat === 'valide'">
          <p class="grille__etat grille__etat--valide">
            <CspIcon
              name="ri:checkbox-circle-fill"
              aria-hidden="true"
            />
            Classement validé par {{ reponse?.qui }} le {{ dateDe(reponse?.le ?? classement!.le) }}
          </p>
          <p class="grille__aide">
            Envoyé par {{ classement!.par }} le {{ dateDe(classement!.le) }}
          </p>
          <p
            v-if="remontees"
            class="grille__aide"
          >
            {{ remontees }} candidat{{ remontees > 1 ? 's' : '' }} remonté{{ remontees > 1 ? 's' : '' }} au-dessus du rang des notes
          </p>
        </template>

        <!-- En vérification -->
        <template v-else-if="etat === 'en_verification'">
          <p class="grille__etat">
            <CspIcon
              name="ri:time-line"
              aria-hidden="true"
            />
            {{ valideur ? 'Classement à vérifier' : `Envoyé pour vérification à ${VALIDEURS.join(', ')}` }}
          </p>
          <p class="grille__aide">
            Envoyé par {{ classement!.par }} le {{ dateDe(classement!.le) }}
          </p>
          <div
            v-if="valideur"
            class="grille__actions"
          >
            <CspButton
              label="Demander un changement d'ordre"
              variant="secondary"
              size="sm"
              @click="demandeChangement = true"
            />
            <CspButton
              label="Valider le classement"
              icon="ri:check-line"
              is-icon-left
              size="sm"
              @click="repondreClassement(recrutementUuid, 'valide')"
            />
          </div>
        </template>

        <!-- En cours de remplissage (ou changement demandé) -->
        <template v-else>
          <p class="grille__aide">
            {{ nonEvalues ? `${nonEvalues} ${pluralize(nonEvalues, 'candidature')} à évaluer` : 'Toutes les candidatures sont évaluées' }}
          </p>
          <CspButton
            v-if="!valideur"
            :label="etat === 'a_revoir' ? 'Valider et renvoyer pour vérification' : 'Valider et envoyer pour vérification'"
            icon="ri:send-plane-line"
            is-icon-left
            size="sm"
            @click="validation = true"
          />
          <p
            v-else
            class="grille__aide"
          >
            En préparation par l'équipe de recrutement
          </p>
        </template>
      </div>
    </section>

    <CspCallout
      v-if="etat === 'a_revoir' && reponse"
      variant="warning"
      :title="`Changement d'ordre demandé par ${reponse.qui} le ${dateDe(reponse.le)}`"
      :description="reponse.commentaire"
    />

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
      <template v-if="valideur">
        — Grille en lecture seule.
      </template>
      <template v-else-if="envoye">
        — Notes figées : le classement est envoyé.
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
  <DemanderChangement
    v-model:open="demandeChangement"
    :recrutement-uuid="recrutementUuid"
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

.grille__demo {
  align-self: flex-start;
  padding: 0.5rem 0.75rem;
  border: 1px dashed var(--border-default-grey);
  border-radius: 0.25rem;
}

.grille__etat {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  margin: 0;
  color: var(--text-title-grey);
  font-size: 0.875rem;
  font-weight: 500;

  &--valide {
    color: var(--text-default-success);
  }
}

.grille__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.5rem;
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

:deep(.grille-rang) {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
}

:deep(.grille-rang__remonte) {
  color: var(--text-action-high-blue-france);
}

:deep(.grille-rang__fleches) {
  display: inline-flex;
  flex-direction: column;
}

:deep(.grille-rang__fleche) {
  display: inline-flex;
  padding: 0;
  border: 0;
  border-radius: 0.125rem;
  background: transparent;
  color: var(--text-action-high-blue-france);
  line-height: 0;
  cursor: pointer;

  &:hover:not(:disabled) {
    background: var(--background-default-grey-hover);
  }

  &:disabled {
    color: var(--text-disabled-grey);
    cursor: default;
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
  }
}

:deep(.grille-vide) {
  color: var(--text-mention-grey);
}
</style>
