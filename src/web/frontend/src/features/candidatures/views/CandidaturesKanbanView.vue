<script setup lang="ts">
import type { MotifRefus } from '../types'
import type { KanbanDropEvent } from '@/composables/dnd/useKanbanDnd'
import { useQuery } from '@pinia/colada'
import { computed, ref, toRef } from 'vue'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspSkeletonKanban from '@/components/base/CspSkeleton/CspSkeletonKanban.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { markKanbanCardMoved } from '@/composables/dnd/useKanbanDnd'
import { useRecrutementDetail } from '@/features/recrutements/composables/useRecrutementDetail'
import { can } from '@/utils/authorizedActions'
import { pluralize } from '@/utils/format'
import CandidaturesKanbanBoard from '../components/CandidaturesKanbanBoard.vue'
import CandidaturesNoMatch from '../components/CandidaturesNoMatch.vue'
import ChangerEtapeDrawer from '../components/ChangerEtapeDrawer.vue'
import RefusCandidatureDialog from '../components/RefusCandidatureDialog.vue'
import { useCandidatureLinkFocus } from '../composables/useCandidatureLinkFocus'
import { provideCandidatureSequence } from '../composables/useCandidatureNavigation'
import { useCandidaturesFilters } from '../composables/useCandidaturesFilters'
import { publishCandidaturesToolbar } from '../composables/useCandidaturesToolbar'
import { useEtapeChangeMutation } from '../composables/useEtapeChangeMutation'
import { useKanbanSelection } from '../composables/useKanbanSelection'
import { useRefusCandidature } from '../composables/useRefusCandidature'
import { candidatureListeQuery } from '../queries'
import { groupCandidaturesByEtape } from '../utils/kanban'

const props = defineProps<{
  organismeUuid: string
  recrutementUuid: string
}>()

const liste = useQuery(() => candidatureListeQuery(props))
const candidatureKanban = computed(() => liste.data.value ? groupCandidaturesByEtape(liste.data.value) : [])

const recrutementEtapes = computed(() => liste.data.value?.etapes ?? [])

const { recrutementDetail, pending: pendingDetail } = useRecrutementDetail(() => props)
const canChangeEtape = computed(() => can(recrutementDetail.value?.authorized_actions, 'change_etape_candidatures'))

const { changeEtape } = useEtapeChangeMutation(() => props)

const filters = useCandidaturesFilters()
const filteredEtapes = computed(() => filters.filterEtapes(candidatureKanban.value))

function findCandidature(uuid: string) {
  for (const etape of candidatureKanban.value) {
    const found = etape.candidatures.find(candidature => candidature.uuid === uuid)
    if (found) {
      return found
    }
  }
  return null
}

provideCandidatureSequence(candidatureUuid =>
  filteredEtapes.value
    .find(etape => etape.candidatures.some(({ uuid }) => uuid === candidatureUuid))
    ?.candidatures
    .map(({ uuid }) => uuid) ?? [])

useCandidatureLinkFocus()

const showSkeleton = useMinimumPending(computed(() => liste.isPending.value || pendingDetail.value))

const {
  selectedCandidatures,
  selectedCount,
  currentEtapeUuid,
  isColumnSelected,
  toggleColumnSelection,
  toggleCandidatureSelection,
  clearSelection,
} = useKanbanSelection(toRef(() => filteredEtapes.value))

const boardId = computed(() => `kanban-${props.recrutementUuid}`)
const isDrawerOpen = ref(false)
const refus = useRefusCandidature(() => props.organismeUuid, recrutementEtapes)

const canRefuseSelection = computed(() =>
  refus.refusEtapeUuid.value !== null && currentEtapeUuid.value !== refus.refusEtapeUuid.value,
)

const sourceEtape = computed(() => {
  if (!currentEtapeUuid.value) {
    return null
  }
  return filteredEtapes.value.find(e => e.uuid === currentEtapeUuid.value) ?? null
})

const selectedCandidats = computed(() =>
  selectedCandidatures.value.map(({ candidature }) => candidature.candidat),
)

const selectedCandidatureUuids = computed(() =>
  new Set(selectedCandidatures.value.map(({ candidature }) => candidature.uuid)),
)

function handleMove({ sourceColumnId, targetColumnId, cardId }: KanbanDropEvent) {
  if (sourceColumnId === targetColumnId) {
    return
  }

  const candidature = findCandidature(cardId)
  if (!candidature) {
    return
  }
  refus.moveOrAskRejectionReason(
    targetColumnId,
    [candidature.candidat],
    (motifRefus) => {
      markKanbanCardMoved(boardId.value, cardId)
      void changeEtape({ etapeCibleUuid: targetColumnId, candidatureUuids: [cardId], motifRefus }, { candidats: [candidature.candidat] })
    },
  )
}

function handleOpenChangerEtape(): void {
  isDrawerOpen.value = true
}

function handleRefuser(): void {
  if (refus.refusEtapeUuid.value) {
    handleConfirmBatchMove(refus.refusEtapeUuid.value)
  }
}

function handleConfirmBatchMove(targetEtapeUuid: string): void {
  refus.moveOrAskRejectionReason(
    targetEtapeUuid,
    selectedCandidats.value,
    motifRefus => applyBatchMove(targetEtapeUuid, motifRefus),
  )
}

function applyBatchMove(targetEtapeUuid: string, motifRefus?: MotifRefus): void {
  const candidatureUuids = [...selectedCandidatureUuids.value]
  if (candidatureUuids.length > 0) {
    void changeEtape({ etapeCibleUuid: targetEtapeUuid, candidatureUuids, motifRefus }, { candidats: selectedCandidats.value })
  }

  clearSelection()
  isDrawerOpen.value = false
}

const filteredCount = computed(() => filteredEtapes.value.reduce((sum, etape) => sum + etape.candidatures.length, 0))
const countLabel = computed(() => `${filteredCount.value} ${pluralize(filteredCount.value, 'candidature')}`)
const hasNoMatch = computed(() => filters.hasNoMatch(liste.data.value?.results ?? []))

const selectionLabel = computed(() =>
  `${selectedCount.value} ${pluralize(selectedCount.value, 'candidature sélectionnée', 'candidatures sélectionnées')}`,
)

publishCandidaturesToolbar(() => ({
  count: liste.error.value ? '' : countLabel.value,
  pending: showSkeleton.value,
  selectionCount: selectedCount.value,
  selectionLabel: selectionLabel.value,
  selectionActions: canChangeEtape.value
    ? [
        { label: 'Changer d\'étape', icon: 'ri:arrow-left-right-line', onClick: handleOpenChangerEtape },
        ...(canRefuseSelection.value ? [{ label: 'Refuser', icon: 'ri:close-line', onClick: handleRefuser }] : []),
      ]
    : [],
}))
</script>

<template>
  <CspAsyncSection
    fill
    :pending="showSkeleton"
    :error="liste.error.value"
    loading-label="Chargement des candidatures"
    error-title="Une erreur est survenue lors du chargement des candidatures."
  >
    <template #skeleton>
      <CspSkeletonKanban />
    </template>

    <CandidaturesNoMatch
      v-if="hasNoMatch"
      class="candidatures-kanban-view__no-match"
    />

    <CandidaturesKanbanBoard
      :etapes="filteredEtapes"
      :board-id="boardId"
      :is-column-selected="isColumnSelected"
      :can-change-etape="canChangeEtape"
      @move="handleMove"
      @toggle-column-selection="toggleColumnSelection"
    />

    <ChangerEtapeDrawer
      :open="isDrawerOpen && !refus.isOpen.value"
      :source-etape="sourceEtape"
      :selected-candidature-uuids="selectedCandidatureUuids"
      :etapes="recrutementEtapes"
      @update:open="isDrawerOpen = $event"
      @confirm="handleConfirmBatchMove"
      @toggle-candidature="toggleCandidatureSelection"
    />

    <RefusCandidatureDialog
      :open="refus.isOpen.value"
      :candidats="refus.candidats.value"
      :motifs="refus.motifs.value"
      :motifs-unavailable="refus.motifsUnavailable.value"
      @confirm="refus.confirm"
      @cancel="refus.cancel"
    />
  </CspAsyncSection>

  <router-view />
</template>

<style scoped lang="scss">
.candidatures-kanban-view__no-match {
  margin-bottom: var(--csp-space-3);
}
</style>
