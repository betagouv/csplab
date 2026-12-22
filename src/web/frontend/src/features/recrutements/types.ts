import type { RecrutementParams } from '@/api/params'
import type { ActivityPageParams } from '@/features/activities/types'
import type { components } from '@/types/api'

export type PaginatedRecrutementsActifsResponse = components['schemas']['PaginatedRecrutementsActifsList']

export type PaginatedRecrutementsArchivesResponse = components['schemas']['PaginatedRecrutementsArchivesList']

export type RecrutementsActifs = components['schemas']['RecrutementsActifs']

export type RecrutementsArchives = components['schemas']['RecrutementsArchives']

export type RecrutementBase = RecrutementsActifs | RecrutementsArchives

export type RecrutementDetail = components['schemas']['RecrutementDetail']

export type RecrutementKey = 'actifs' | 'archives'

export type NatureOffre = components['schemas']['NatureOffreEnum']

export type AssignationResponsablePayload = components['schemas']['SetRecrutementsResponsable']

export type AssignationResponsableResultat = components['schemas']['SetRecrutementsResponsableResultat']

export type RecrutementActivitiesParams = RecrutementParams & ActivityPageParams
