import type { Activity } from '@/features/activities/types'
import type { AssignationResponsablePayload, AssignationResponsableResultat, RecrutementDetail, RecrutementsActifs, RecrutementsArchives } from '@/features/recrutements/types'
import { delay } from 'msw'
import { RECRUTEMENT_DETAIL } from '@/test/fixtures/candidatures'
import { RECRUTEMENTS_ACTIFS, RECRUTEMENTS_ARCHIVES } from '@/test/fixtures/recrutements'
import { exceptSegments, failure, http } from './http'

const ACTIFS = '/recruteur/organismes/{organisme_uuid}/recrutements/actifs'
const ARCHIVES = '/recruteur/organismes/{organisme_uuid}/recrutements/archives'
const DETAIL = '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}'
const RESPONSABLE = '/recruteur/organismes/{organisme_uuid}/recrutements/responsable'
const ACTIVITIES = '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/logs'

// {recrutement_uuid} also matches the list paths once server.use() puts a detail handler first.
const LIST_SEGMENTS = ['actifs', 'archives']

function detail(resolve: Parameters<typeof http.get<typeof DETAIL>>[1]) {
  return http.get(DETAIL, exceptSegments(LIST_SEGMENTS, 'recrutement_uuid', resolve))
}

export function recrutementsActifs(results: RecrutementsActifs[] = RECRUTEMENTS_ACTIFS) {
  return http.get(ACTIFS, ({ response }) => response(200).json({ count: results.length, results }))
}

export function recrutementsActifsFailure(status: number) {
  return http.get(ACTIFS, ({ response }) => response.untyped(failure(status)))
}

export function recrutementsActifsPending() {
  return http.get(ACTIFS, () => delay('infinite'))
}

export function recrutementsArchives(
  results: RecrutementsArchives[] = RECRUTEMENTS_ARCHIVES,
  onRequest?: (organismeUuid: string) => void,
) {
  return http.get(ARCHIVES, ({ params, response }) => {
    onRequest?.(params.organisme_uuid)
    return response(200).json({ count: results.length, results })
  })
}

export function recrutementsArchivesFailure(status: number) {
  return http.get(ARCHIVES, ({ response }) => response.untyped(failure(status)))
}

export function recrutementDetail(recrutement: RecrutementDetail = RECRUTEMENT_DETAIL) {
  return detail(({ response }) => response(200).json(recrutement))
}

export function recrutementDetailFailure(status: number) {
  return detail(({ response }) => response.untyped(failure(status)))
}

export function recrutementDetailPending() {
  return detail(() => delay('infinite'))
}

export function responsableAssignment(
  resultat: AssignationResponsableResultat = { reussites: [], echecs: [] },
  onRequest?: (organismeUuid: string, payload: AssignationResponsablePayload) => void,
) {
  return http.put(RESPONSABLE, async ({ params, request, response }) => {
    onRequest?.(params.organisme_uuid, await request.json())
    return response(200).json(resultat)
  })
}

export function recrutementActivities(
  results: Activity[] = [],
  count = results.length,
  onRequest?: (page: string | null, limit: string | null, eventTypes: string[]) => void | Promise<void>,
) {
  return http.get(ACTIVITIES, async ({ query, response }) => {
    await onRequest?.(query.get('page'), query.get('limit'), query.getAll('event_type'))
    return response(200).json({ count, results })
  })
}

export function recrutementActivitiesByType(resolve: (eventTypes: string[]) => Activity[] | Promise<Activity[]>) {
  return http.get(ACTIVITIES, async ({ query, response }) => {
    const results = await resolve(query.getAll('event_type'))
    return response(200).json({ count: results.length, results })
  })
}

export function recrutementActivitiesFailure(status: number) {
  return http.get(ACTIVITIES, ({ response }) => response.untyped(failure(status)))
}

export const recrutementsHandlers = [
  recrutementsActifs(),
  recrutementsArchives(),
  recrutementDetail(),
  recrutementActivities(),
  responsableAssignment(),
]
