import type { CandidatureParams, ConversationParams, DocumentParams, OrganismeAgentParams, OrganismeParams, RecrutementParams } from './params'

export const organismeKeys = {
  all: ['organismes'] as const,
  list: () => {
    return [...organismeKeys.all, 'list'] as const
  },
  listPage: (params: { page: number, filter?: string }) => {
    return [...organismeKeys.list(), params.page, params.filter ?? null] as const
  },
  search: (nom: string) => {
    return [...organismeKeys.all, 'recherche', nom] as const
  },
  root: (params: OrganismeParams) => {
    return [...organismeKeys.all, params.organismeUuid] as const
  },
  detail: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'detail'] as const
  },
  agents: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'parametres', 'agents'] as const
  },
  soleResponsableRecrutements: (params: OrganismeAgentParams) => {
    return [...organismeKeys.agents(params), params.agentUuid, 'recrutements-sole-responsable'] as const
  },
  etapes: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'parametres', 'etapes'] as const
  },
  tags: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'parametres', 'tags'] as const
  },
  motifsRefus: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'parametres', 'motifs-refus'] as const
  },
  recrutementsActifs: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'recrutements-actifs'] as const
  },
  recrutementsArchives: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'recrutements-archives'] as const
  },
  activities: (params: OrganismeParams) => {
    return [...organismeKeys.root(params), 'logs'] as const
  },
  activitiesPage: (params: OrganismeParams & { page: number, eventTypes: string[] }) => {
    return [...organismeKeys.activities(params), params.eventTypes, params.page] as const
  },
}

export const recrutementKeys = {
  root: (params: RecrutementParams) => {
    return [...organismeKeys.root(params), 'recrutements', params.recrutementUuid] as const
  },
  detail: (params: RecrutementParams) => {
    return [...recrutementKeys.root(params), 'detail'] as const
  },
  etapes: (params: RecrutementParams) => {
    return [...recrutementKeys.root(params), 'etapes'] as const
  },
  equipe: (params: RecrutementParams) => {
    return [...recrutementKeys.root(params), 'parametres', 'agents'] as const
  },
  liste: (params: RecrutementParams) => {
    return [...recrutementKeys.root(params), 'liste'] as const
  },
  activities: (params: RecrutementParams) => {
    return [...recrutementKeys.root(params), 'logs'] as const
  },
  activitiesPage: (params: RecrutementParams & { page: number, eventTypes: string[] }) => {
    return [...recrutementKeys.activities(params), params.eventTypes, params.page] as const
  },
}

export const candidatureKeys = {
  root: (params: CandidatureParams) => {
    return [...recrutementKeys.root(params), 'candidatures', params.candidatureUuid] as const
  },
  detail: (params: CandidatureParams) => {
    return [...candidatureKeys.root(params), 'detail'] as const
  },
  documents: (params: CandidatureParams) => {
    return [...candidatureKeys.root(params), 'documents'] as const
  },
  document: (params: DocumentParams) => {
    return [...candidatureKeys.documents(params), params.documentUuid] as const
  },
  notes: (params: CandidatureParams) => {
    return [...candidatureKeys.root(params), 'notes'] as const
  },
  activites: (params: CandidatureParams) => {
    return [...candidatureKeys.root(params), 'logs'] as const
  },
  activitesList: (params: CandidatureParams & { limit?: number }) => {
    return [...candidatureKeys.activites(params), params.limit ?? null] as const
  },
  conversations: (params: CandidatureParams) => {
    return [...candidatureKeys.root(params), 'conversations'] as const
  },
  conversation: (params: ConversationParams) => {
    return [...candidatureKeys.conversations(params), params.conversationUuid] as const
  },
}
