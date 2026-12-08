<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : copie du kanban de l'application, pour afficher le rappel du classement sur les cartes */
import type { KanbanDropEvent } from '@/composables/dnd/useKanbanDnd'
import type { MotifRefus } from '@/features/candidatures/types'
import { useQuery } from '@pinia/colada'
import { computed, ref, toRef } from 'vue'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspSkeletonKanban from '@/components/base/CspSkeleton/CspSkeletonKanban.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { markKanbanCardMoved } from '@/composables/dnd/useKanbanDnd'
import ChangerEtapeDrawer from '@/features/candidatures/components/ChangerEtapeDrawer.vue'
import RefusCandidatureDialog from '@/features/candidatures/components/RefusCandidatureDialog.vue'
import { useCandidatureLinkFocus } from '@/features/candidatures/composables/useCandidatureLinkFocus'
import { provideCandidatureSequence } from '@/features/candidatures/composables/useCandidatureNavigation'
import { useCandidaturesFilters } from '@/features/candidatures/composables/useCandidaturesFilters'
import { publishCandidaturesToolbar } from '@/features/candidatures/composables/useCandidaturesToolbar'
import { useEtapeChangeMutation } from '@/features/candidatures/composables/useEtapeChangeMutation'
import { useKanbanSelection } from '@/features/candidatures/composables/useKanbanSelection'
import { useRefusCandidature } from '@/features/candidatures/composables/useRefusCandidature'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { groupCandidaturesByEtape } from '@/features/candidatures/utils/kanban'
import { useRecrutementDetail } from '@/features/recrutements/composables/useRecrutementDetail'
import { can } from '@/utils/authorizedActions'
import { pluralize } from '@/utils/format'
import CandidaturesKanbanBoard from './KanbanBoardProto.vue'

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
      void changeEtape({ etapeCibleUuid: targetColumnId, candidatureUuids: [cardId], motifRefus }, [candidature.candidat])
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
    void changeEtape({ etapeCibleUuid: targetEtapeUuid, candidatureUuids, motifRefus }, selectedCandidats.value)
  }

  clearSelection()
  isDrawerOpen.value = false
}

const countLabel = computed(() => {
  const count = filteredEtapes.value.reduce((sum, etape) => sum + etape.candidatures.length, 0)
  return `${count} ${pluralize(count, 'candidature')}`
})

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
