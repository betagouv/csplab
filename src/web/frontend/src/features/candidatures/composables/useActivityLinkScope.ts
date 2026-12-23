import type { MaybeRefOrGetter } from 'vue'
import type { CandidatureParams } from '@/api/params'
import type { ActivityLinkScope } from '@/features/activities/utils/activityLocation'
import { computed, toValue } from 'vue'
import { useCandidaturePanelRoutes } from './useCandidaturePanelRoutes'

export function useActivityLinkScope(candidature: MaybeRefOrGetter<CandidatureParams>) {
  const { layout } = useCandidaturePanelRoutes()

  const scope = computed<ActivityLinkScope>(() => {
    const { organismeUuid, recrutementUuid } = toValue(candidature)
    return { organismeUuid, recrutementUuid, candidaturesLayout: layout.value }
  })

  return { scope }
}
