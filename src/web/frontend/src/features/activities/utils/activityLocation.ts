import type { RouteLocationRaw } from 'vue-router'
import type { CandidaturesLayoutName } from '@/router/names'
import { CANDIDATURE_PANEL_ROUTE_NAMES, CANDIDATURES_LAYOUT_ROUTE_NAMES, ORGANISME_TAB_ROUTE_NAMES, RECRUTEMENT_ETAPES_ROUTE_NAME } from '@/router/names'

export type ActivityLink
  = | { target: 'conversation', candidatureUuid: string, conversationUuid: string }
    | { target: 'documents', candidatureUuid: string }
    | { target: 'candidature', candidatureUuid: string }
    | { target: 'recrutement', recrutementUuid: string }
    | { target: 'recrutementEtapes', recrutementUuid: string }
    | { target: 'organismeEtapes' }
    | { target: 'organismeTags' }

export interface ActivityLinkScope {
  organismeUuid: string
  recrutementUuid?: string
  candidaturesLayout?: CandidaturesLayoutName
  canCustomizeRecrutementEtapes?: boolean
}

export function activityLocation(link: ActivityLink, scope: ActivityLinkScope): RouteLocationRaw | undefined {
  const { organismeUuid, recrutementUuid, candidaturesLayout = 'kanban', canCustomizeRecrutementEtapes = false } = scope
  switch (link.target) {
    case 'organismeEtapes':
      return { name: ORGANISME_TAB_ROUTE_NAMES.etapes, params: { organismeUuid } }
    case 'organismeTags':
      return { name: ORGANISME_TAB_ROUTE_NAMES.tags, params: { organismeUuid } }
    case 'recrutement':
      return { name: CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban, params: { organismeUuid, recrutementUuid: link.recrutementUuid } }
    case 'recrutementEtapes':
      return canCustomizeRecrutementEtapes
        ? { name: RECRUTEMENT_ETAPES_ROUTE_NAME, params: { organismeUuid, recrutementUuid: link.recrutementUuid } }
        : undefined
  }
  if (!recrutementUuid) {
    return undefined
  }
  const { tabs, conversations } = CANDIDATURE_PANEL_ROUTE_NAMES[candidaturesLayout]
  const params = { organismeUuid, recrutementUuid, candidatureUuid: link.candidatureUuid }
  switch (link.target) {
    case 'conversation':
      return { name: conversations.conversation, params: { ...params, conversationUuid: link.conversationUuid } }
    case 'documents':
      return { name: tabs.documents, params }
    case 'candidature':
      return { name: tabs.candidature, params }
  }
}
