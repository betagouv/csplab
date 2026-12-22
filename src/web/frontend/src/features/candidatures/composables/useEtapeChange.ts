import type { MaybeRefOrGetter, Ref } from 'vue'
import type { CandidatureDetail, MotifRefus } from '../types'
import type { CandidatureParams, RecrutementParams } from '@/api/params'
import { useQuery, useQueryCache } from '@pinia/colada'
import { computed, toValue } from 'vue'
import { candidatureKeys, recrutementKeys } from '@/api/queryKeys'
import { candidatureListeQuery } from '../queries'
import { useCandidaturePanelRoutes } from './useCandidaturePanelRoutes'
import { useEtapeChangeMutation } from './useEtapeChangeMutation'
import { useRefusCandidature } from './useRefusCandidature'

const REOPEN_TOAST_DURATION_MS = 10_000

export function useEtapeChange(
  recrutement: MaybeRefOrGetter<RecrutementParams>,
  candidature: Ref<CandidatureDetail | undefined>,
  leaveMovedCandidature: () => void,
) {
  const liste = useQuery(() => candidatureListeQuery(toValue(recrutement)))
  const recrutementEtapes = computed(() => liste.data.value?.etapes ?? [])
  const { changeEtape } = useEtapeChangeMutation(recrutement)
  const { openCandidature } = useCandidaturePanelRoutes()
  const queryCache = useQueryCache()
  const refus = useRefusCandidature(() => toValue(recrutement).organismeUuid, recrutementEtapes)

  // Someone else may have moved the candidature while the toast was displayed.
  function reopen(params: CandidatureParams): void {
    void queryCache.invalidateQueries({ key: recrutementKeys.liste(params) })
    void queryCache.invalidateQueries({ key: candidatureKeys.root(params) })
    openCandidature(params)
  }

  function confirm(targetEtapeUuid: string, motifRefus?: MotifRefus): void {
    const moved = candidature.value
    const target = recrutementEtapes.value.find(candidate => candidate.uuid === targetEtapeUuid)
    if (!moved || !target) {
      return
    }

    const movedParams = { ...toValue(recrutement), candidatureUuid: moved.uuid }
    leaveMovedCandidature()
    void changeEtape(
      { etapeCibleUuid: targetEtapeUuid, candidatureUuids: [moved.uuid], motifRefus },
      {
        candidats: [moved.candidat],
        duration: REOPEN_TOAST_DURATION_MS,
        action: { label: 'Revenir à cette candidature', onSelect: () => reopen(movedParams) },
      },
    )
  }

  function request(targetEtapeUuid: string): void {
    if (!candidature.value) {
      return
    }
    refus.moveOrAskRejectionReason(
      targetEtapeUuid,
      [candidature.value.candidat],
      motifRefus => confirm(targetEtapeUuid, motifRefus),
    )
  }

  return { etapes: recrutementEtapes, request, refus }
}
