import type { OrganismeParams } from '@/api/params'
import type { ActivityPageParams } from '@/features/activities/types'
import type { components } from '@/types/api'

export type OrganismesList = components['schemas']['OrganismesList']

export type PaginatedOrganismesListList = components['schemas']['PaginatedOrganismesListList']

export interface OrganismesPageParams {
  page: number
  filter?: string
}

export type OrganismeRecherche = components['schemas']['OrganismeRecherche']

export type OrganismeDetail = components['schemas']['OrganismeDetail']

export type CreateOrganismePayload = components['schemas']['CreateOrganisme']

export type UpdateOrganismePayload = components['schemas']['UpdateOrganisme']

export interface SiretRejection {
  siret: string
  message: string
}

export type Versant = components['schemas']['VersantEnum']

export type AgentOrganisme = components['schemas']['AgentOrganisme']

export type Role = components['schemas']['RoleEnum']

export type OffreRole = components['schemas']['OffreRoleEnum']

export type SetAgentRolePayload = components['schemas']['SetAgentRoleOnOrganisme']

export type AgentRoles = Pick<SetAgentRolePayload, 'role' | 'offre_role'>

export type UpdateAgentRolePayload = components['schemas']['UpdateAgentOrganisme']

export type SoleResponsableRecrutement = components['schemas']['SoleResponsableRecrutement']

export type OrganismeActivitiesParams = OrganismeParams & ActivityPageParams
