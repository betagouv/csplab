import type { OrganismeRead } from '@/api/organismes'
import type { Activity } from '@/features/activities/types'
import type {
  AgentOrganisme,
  CreateOrganismePayload,
  OrganismeDetail,
  OrganismeRecherche,
  OrganismesList,
  SetAgentRolePayload,
  SoleResponsableRecrutement,
  UpdateAgentRolePayload,
  UpdateOrganismePayload,
} from '@/features/organismes/types'
import { delay } from 'msw'
import { AGENT_ORGANISME, CREATED_ORGANISME, ORGANISME_DETAIL, ORGANISME_RECHERCHE, ORGANISMES } from '@/test/fixtures/organismes'
import { exceptSegments, failure, http } from './http'

const ORGANISMES_PATH = '/recruteur/organismes'
const SEARCH_PATH = '/recruteur/organismes/recherche'
const ORGANISME_PATH = '/recruteur/organismes/{organisme_uuid}'
const AGENTS_PATH = '/recruteur/organismes/{organisme_uuid}/parametres/agents'
const SOLE_RESPONSABLE_PATH = '/recruteur/organismes/{organisme_uuid}/parametres/agents/{agent_uuid}/recrutements-sole-responsable'
const ACTIVITIES_PATH = '/recruteur/organismes/{organisme_uuid}/logs'

const FIXED_SEGMENTS = ['recherche']

function detail(resolve: Parameters<typeof http.get<typeof ORGANISME_PATH>>[1]) {
  return http.get(ORGANISME_PATH, exceptSegments(FIXED_SEGMENTS, 'organisme_uuid', resolve))
}

export function organismes(
  results: OrganismesList[] = ORGANISMES,
  onRequest?: (query: { page: string | null, filter: string | null }) => void,
  count = results.length,
) {
  return http.get(ORGANISMES_PATH, ({ query, response }) => {
    onRequest?.({ page: query.get('page'), filter: query.get('filter') })
    return response(200).json({ count, results })
  })
}

export function organismesPending() {
  return http.get(ORGANISMES_PATH, () => delay('infinite'))
}

export function organismesFailure(status: number) {
  return http.get(ORGANISMES_PATH, ({ response }) => response.untyped(failure(status)))
}

export function organismeCreation(
  organisme: OrganismeDetail = CREATED_ORGANISME,
  onRequest?: (payload: CreateOrganismePayload) => void,
) {
  return http.post(ORGANISMES_PATH, async ({ request, response }) => {
    onRequest?.(await request.json())
    return response(201).json(organisme)
  })
}

export function organismeCreationFailure(status: number, body?: Record<string, unknown>) {
  return http.post(ORGANISMES_PATH, ({ response }) => response.untyped(failure(status, body)))
}

export function organismeUpdate(
  organisme: OrganismeDetail = ORGANISME_DETAIL,
  onRequest?: (organismeUuid: string, payload: UpdateOrganismePayload) => void,
) {
  return http.put(ORGANISME_PATH, async ({ params, request, response }) => {
    onRequest?.(params.organisme_uuid, await request.json())
    return response(200).json(organisme)
  })
}

export function organismesSearch(
  results: OrganismeRecherche[] = [ORGANISME_RECHERCHE],
  onRequest?: (nom: string | null) => void,
) {
  return http.get(SEARCH_PATH, ({ query, response }) => {
    onRequest?.(query.get('nom'))
    return response(200).json(results)
  })
}

export function organismeDetail(
  organisme: OrganismeRead = ORGANISME_DETAIL,
  onRequest?: (organismeUuid: string) => void | Promise<void>,
) {
  return detail(async ({ params, response }) => {
    await onRequest?.(params.organisme_uuid)
    return response(200).json(organisme)
  })
}

export function organismeDetailPending(onRequest?: (organismeUuid: string) => void) {
  return detail(({ params }) => {
    onRequest?.(params.organisme_uuid)
    return delay('infinite')
  })
}

export function organismeDetailFailure(status: number) {
  return detail(({ response }) => response.untyped(failure(status)))
}

export function organismeAgents(
  agents: AgentOrganisme[] = [AGENT_ORGANISME],
  onRequest?: (organismeUuid: string) => void,
) {
  return http.get(AGENTS_PATH, ({ params, response }) => {
    onRequest?.(params.organisme_uuid)
    return response(200).json(agents)
  })
}

export function organismeAgentAddition(
  agent: AgentOrganisme = AGENT_ORGANISME,
  onRequest?: (organismeUuid: string, payload: SetAgentRolePayload) => void | Promise<void>,
) {
  return http.post(AGENTS_PATH, async ({ params, request, response }) => {
    await onRequest?.(params.organisme_uuid, await request.json())
    return response(201).json(agent)
  })
}

export function organismeAgentAdditionFailure(status: number, body?: Record<string, unknown>) {
  return http.post(AGENTS_PATH, ({ response }) => response.untyped(failure(status, body)))
}

export function organismeAgentUpdate(
  agent: AgentOrganisme = AGENT_ORGANISME,
  onRequest?: (organismeUuid: string, payload: UpdateAgentRolePayload) => void,
) {
  return http.put(AGENTS_PATH, async ({ params, request, response }) => {
    onRequest?.(params.organisme_uuid, await request.json())
    return response(200).json(agent)
  })
}

export function organismeAgentUpdateFailure(status: number) {
  return http.put(AGENTS_PATH, ({ response }) => response.untyped(failure(status)))
}

export function soleResponsableRecrutements(
  recrutements: SoleResponsableRecrutement[] = [],
  onRequest?: (organismeUuid: string, agentUuid: string) => void | Promise<void>,
) {
  return http.get(SOLE_RESPONSABLE_PATH, async ({ params, response }) => {
    await onRequest?.(params.organisme_uuid, params.agent_uuid)
    return response(200).json(recrutements)
  })
}

export function soleResponsableRecrutementsFailure(status: number) {
  return http.get(SOLE_RESPONSABLE_PATH, ({ response }) => response.untyped(failure(status)))
}

export function organismeActivities(results: Activity[] = [], onRequest?: (eventTypes: string[]) => void | Promise<void>) {
  return http.get(ACTIVITIES_PATH, async ({ query, response }) => {
    await onRequest?.(query.getAll('event_type'))
    return response(200).json({ count: results.length, results })
  })
}

export const organismesHandlers = [
  organismes(),
  organismeCreation(),
  organismeUpdate(),
  organismesSearch(),
  organismeDetail(),
  organismeAgents(),
  organismeAgentAddition(),
  organismeAgentUpdate(),
  soleResponsableRecrutements(),
  organismeActivities(),
]
