import type { RouteLocationRaw } from 'vue-router'

export const HOME_ROUTE_NAME = 'home'
export const NOT_FOUND_ROUTE_NAME = 'not-found'
export const ORGANISMES_ROUTE_NAME = 'organismes'
export const ORGANISME_HOME_ROUTE_NAME = 'organisme-home'

export const ORGANISME_NAV_ROUTE_NAMES = {
  parametres: 'organisme-parametres',
  recrutements: 'organisme-recrutements',
} as const

export const ORGANISME_TAB_ROUTE_NAMES = {
  membres: 'organisme',
  etapes: 'organisme-etapes',
  tags: 'organisme-tags',
  historique: 'organisme-historique',
} as const

export const RECRUTEMENTS_TAB_ROUTE_NAMES = {
  actifs: 'recrutements',
  archives: 'recrutements-archives',
} as const

export const RECRUTEMENT_ETAPES_ROUTE_NAME = 'recrutement-etapes-recrutement'

export const CANDIDATURES_LAYOUT_ROUTE_NAMES = {
  kanban: 'recrutement-candidatures-kanban',
  liste: 'recrutement-candidatures',
} as const

export type CandidaturesLayoutName = keyof typeof CANDIDATURES_LAYOUT_ROUTE_NAMES

export const RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES = {
  candidatures: CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban,
  historique: 'recrutement-historique',
  equipe: 'recrutement-equipe',
} as const

function panelRouteNames(prefix: string) {
  const tabs = {
    candidature: prefix,
    historique: `${prefix}-historique`,
    documents: `${prefix}-documents`,
    notes: `${prefix}-notes`,
    messages: `${prefix}-messages`,
  }
  return {
    tabs,
    conversations: {
      conversations: tabs.messages,
      create: `${prefix}-nouvelle-conversation`,
      conversation: `${prefix}-conversation`,
    },
    notes: {
      notes: tabs.notes,
      create: `${prefix}-nouvelle-note`,
    },
  }
}

export type CandidaturePanelRouteNames = ReturnType<typeof panelRouteNames>

export const CANDIDATURE_PANEL_ROUTE_NAMES = {
  kanban: panelRouteNames('recrutement-candidature'),
  liste: panelRouteNames('recrutement-liste-candidature'),
} as const satisfies Record<CandidaturesLayoutName, CandidaturePanelRouteNames>

export function organismeHomeLocation(organismeUuid: string): RouteLocationRaw {
  return { name: ORGANISME_HOME_ROUTE_NAME, params: { organismeUuid } }
}

export function recrutementsListLocation(
  organismeUuid: string,
  archive: boolean | undefined,
): RouteLocationRaw {
  return {
    name: RECRUTEMENTS_TAB_ROUTE_NAMES[archive ? 'archives' : 'actifs'],
    params: { organismeUuid },
  }
}

declare module 'vue-router' {
  interface RouteMeta {
    candidaturesLayout?: CandidaturesLayoutName
  }
}
