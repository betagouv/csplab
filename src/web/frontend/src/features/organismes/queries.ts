import type { QueryCache } from '@pinia/colada'
import type { OrganismeActivitiesParams, OrganismesPageParams } from './types'
import type { OrganismeAgentParams, OrganismeParams } from '@/api/params'
import { defineQueryOptions } from '@pinia/colada'
import { organismeKeys } from '@/api/queryKeys'
import { isPageOfSameList } from '@/features/activities/utils/previousPage'
import { getOrganismeActivities, getOrganismeAgents, getOrganismesPage, getSoleResponsableRecrutements, searchOrganismes } from './api'

export const organismesPageQuery = defineQueryOptions((params: OrganismesPageParams) => {
  return {
    key: organismeKeys.listPage(params),
    query: () => getOrganismesPage(params),
    placeholderData: previous => previous,
  }
})

export const organismesSearchQuery = defineQueryOptions((nom: string) => {
  return {
    key: organismeKeys.search(nom),
    query: () => searchOrganismes(nom),
  }
})

export const organismeAgentsQuery = defineQueryOptions((params: OrganismeParams) => {
  return {
    key: organismeKeys.agents(params),
    query: () => getOrganismeAgents(params),
  }
})

export const soleResponsableRecrutementsQuery = defineQueryOptions((params: OrganismeAgentParams) => {
  return {
    key: organismeKeys.soleResponsableRecrutements(params),
    query: () => getSoleResponsableRecrutements(params),
    // the teams change from the recrutement pages, so the check runs each time the dialog opens
    staleTime: 0,
  }
})

export function invalidateOrganisme(queryCache: QueryCache, params: OrganismeParams) {
  return Promise.all([
    queryCache.invalidateQueries({ key: organismeKeys.list() }),
    queryCache.invalidateQueries({ key: organismeKeys.detail(params) }),
    queryCache.invalidateQueries({ key: organismeKeys.agents(params) }),
  ])
}

export const organismeActivitiesQuery = defineQueryOptions((params: OrganismeActivitiesParams) => {
  const key = organismeKeys.activitiesPage(params)
  return {
    key,
    query: () => getOrganismeActivities(params),
    // any action adds a line, so the history is fetched each time it opens
    staleTime: 0,
    placeholderData: (previous, previousEntry) => isPageOfSameList(key, previousEntry?.key) ? previous : undefined,
  }
})
