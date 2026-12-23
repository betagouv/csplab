import type { MaybeRefOrGetter } from 'vue'
import type { Role } from '../types'
import { useQueryCache } from '@pinia/colada'
import { useFindOrCreateAgent } from '@/features/agents/composables/useFindOrCreateAgent'
import { setAgentRole } from '../api'
import { invalidateOrganisme } from '../queries'

export function useAddAgentToOrganisme(organismeUuid: MaybeRefOrGetter<string>) {
  const queryCache = useQueryCache()

  const { run: add, ...agentSearch } = useFindOrCreateAgent(organismeUuid, {
    action: (agent, role: Role, organismeId) =>
      setAgentRole({ organismeUuid: organismeId }, { agent_id: agent.uuid, role }),
    onSettled: organismeId => invalidateOrganisme(queryCache, { organismeUuid: organismeId }),
  })

  return { ...agentSearch, add }
}
