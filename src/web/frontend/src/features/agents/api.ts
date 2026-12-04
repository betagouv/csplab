import type { Agent, AgentRecherche, CreateAgentPayload } from './types'
import { api } from '@/api/client'

export async function searchAgentByEmail(
  organismeUuid: string,
  email: string,
): Promise<AgentRecherche | null> {
  const { data } = await api.GET('/recruteur/organismes/{organisme_uuid}/parametres/agents/recherche', {
    params: {
      path: { organisme_uuid: organismeUuid },
      query: { email },
    },
  })
  return data![0] ?? null
}

export async function createAgent(payload: CreateAgentPayload): Promise<Agent> {
  const { data } = await api.POST('/recruteur/agents', { body: payload })
  return data!
}
