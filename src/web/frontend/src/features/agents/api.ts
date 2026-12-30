import type { AgentRecherche } from './types'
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
