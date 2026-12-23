import type { MaybeRefOrGetter } from 'vue'
import { useQueryCache } from '@pinia/colada'
import { organismeKeys } from '@/api/queryKeys'
import { useFindOrCreateAgent } from '@/features/agents/composables/useFindOrCreateAgent'
import { setRecrutementsResponsable } from '../api'

export function useAssignResponsable(organismeUuid: MaybeRefOrGetter<string>) {
  const queryCache = useQueryCache()

  const { run: assign, ...agentSearch } = useFindOrCreateAgent(organismeUuid, {
    action: (agent, recrutementIds: string[], organismeId) =>
      setRecrutementsResponsable({ organismeUuid: organismeId }, {
        recrutement_ids: recrutementIds,
        agent_id: agent.uuid,
      }),
    onSettled: organismeId => Promise.all([
      queryCache.invalidateQueries({ key: organismeKeys.root({ organismeUuid: organismeId }) }),
      queryCache.invalidateQueries({ key: organismeKeys.list() }),
    ]),
  })

  return { ...agentSearch, assign }
}
