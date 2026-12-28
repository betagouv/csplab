import type {
  AssignationResponsablePayload,
  AssignationResponsableResultat,
  PaginatedRecrutementsActifsResponse,
  PaginatedRecrutementsArchivesResponse,
  RecrutementActivitiesParams,
  RecrutementDetail,
} from './types'
import type { OrganismeParams, RecrutementParams } from '@/api/params'
import type { PaginatedActivityList } from '@/features/activities/types'
import { api } from '@/api/client'
import { ACTIVITIES_PAGE_SIZE } from '@/features/activities/constants/activity'

export async function getRecrutementDetail({ organismeUuid, recrutementUuid }: RecrutementParams): Promise<RecrutementDetail> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}',
    {
      params: {
        path: {
          organisme_uuid: organismeUuid,
          recrutement_uuid: recrutementUuid,
        },
      },
    },
  )
  return data!
}

export async function getRecrutementsActifs({ organismeUuid }: OrganismeParams): Promise<PaginatedRecrutementsActifsResponse> {
  const { data } = await api.GET('/recruteur/organismes/{organisme_uuid}/recrutements/actifs', {
    params: { path: { organisme_uuid: organismeUuid } },
  })
  return data!
}

export async function getRecrutementsArchives({ organismeUuid }: OrganismeParams): Promise<PaginatedRecrutementsArchivesResponse> {
  const { data } = await api.GET('/recruteur/organismes/{organisme_uuid}/recrutements/archives', {
    params: { path: { organisme_uuid: organismeUuid } },
  })
  return data!
}

export async function setRecrutementsResponsable(
  { organismeUuid }: OrganismeParams,
  payload: AssignationResponsablePayload,
): Promise<AssignationResponsableResultat> {
  const { data } = await api.PUT('/recruteur/organismes/{organisme_uuid}/recrutements/responsable', {
    params: { path: { organisme_uuid: organismeUuid } },
    body: payload,
  })
  return data!
}

export async function getRecrutementActivities({ organismeUuid, recrutementUuid, page, eventTypes }: RecrutementActivitiesParams): Promise<PaginatedActivityList> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/logs',
    {
      params: {
        path: { organisme_uuid: organismeUuid, recrutement_uuid: recrutementUuid },
        query: { page, limit: ACTIVITIES_PAGE_SIZE, event_type: eventTypes },
      },
    },
  )
  return data!
}
