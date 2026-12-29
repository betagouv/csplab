import type { MaybeRefOrGetter } from 'vue'
import type { RecrutementRole } from '../types'
import { useQueryCache } from '@pinia/colada'
import { toValue } from 'vue'
import { useFindOrCreateAgent } from '@/features/agents/composables/useFindOrCreateAgent'
import { addMembreEquipe } from '../api'
import { invalidateEquipeRecrutement } from '../queries'

export function useAddAgentToRecrutement(
  organismeUuid: MaybeRefOrGetter<string>,
  recrutementUuid: MaybeRefOrGetter<string>,
) {
  const queryCache = useQueryCache()
  const params = (organismeId: string) => ({
    organismeUuid: organismeId,
    recrutementUuid: toValue(recrutementUuid),
  })

  const { run: add, ...agentSearch } = useFindOrCreateAgent(organismeUuid, {
    action: (agent, role: RecrutementRole, organismeId) =>
      addMembreEquipe(params(organismeId), {
        agent_id: agent.uuid,
        recrutement_role: role,
      }),
    onSettled: organismeId => invalidateEquipeRecrutement(queryCache, params(organismeId)),
  })

  return { ...agentSearch, add }
}
