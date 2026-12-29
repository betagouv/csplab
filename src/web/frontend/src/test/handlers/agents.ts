import type { AgentRecherche } from '@/features/agents/types'
import { AGENT_RECHERCHE } from '@/test/fixtures/agents'
import { failure, http } from './http'

const SEARCH_PATH = '/recruteur/organismes/{organisme_uuid}/parametres/agents/recherche'

export function agentSearch(
  agent: AgentRecherche = AGENT_RECHERCHE,
  onRequest?: (organismeUuid: string, email: string | null) => void,
) {
  return http.get(SEARCH_PATH, ({ params, query, response }) => {
    onRequest?.(params.organisme_uuid, query.get('email'))
    return response(200).json([agent])
  })
}

export function agentSearchEmpty() {
  return http.get(SEARCH_PATH, ({ response }) => response(200).json([]))
}

export function agentSearchFailure(status: number) {
  return http.get(SEARCH_PATH, ({ response }) => response.untyped(failure(status)))
}

export const agentsHandlers = [
  agentSearch(),
]
