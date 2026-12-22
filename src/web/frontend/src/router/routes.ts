import type { RouteLocationNormalized, RouteRecordRaw } from 'vue-router'
import type { CandidaturePanelRouteNames } from './names'
import type { CandidatureParams } from '@/api/params'
import type { ConversationRouteNames } from '@/features/messages/types'
import { tabMetaFor } from '@/composables/navigation/tabs'
import { CANDIDATURE_PANEL_TAB_LABELS } from '@/features/candidatures/constants/candidature'
import { ORGANISME_TAB_LABELS } from '@/features/organismes/constants/organisme'
import { RECRUTEMENT_DETAIL_TAB_LABELS, RECRUTEMENT_TAB_LABELS } from '@/features/recrutements/constants/recrutement'
import { redirectHome } from './home'
import {
  CANDIDATURE_PANEL_ROUTE_NAMES,
  CANDIDATURES_LAYOUT_ROUTE_NAMES,
  HOME_ROUTE_NAME,
  NOT_FOUND_ROUTE_NAME,
  ORGANISME_HOME_ROUTE_NAME,
  ORGANISME_NAV_ROUTE_NAMES,
  ORGANISME_TAB_ROUTE_NAMES,
  ORGANISMES_ROUTE_NAME,
  RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES,
  RECRUTEMENT_ETAPES_ROUTE_NAME,
  RECRUTEMENTS_TAB_ROUTE_NAMES,
} from './names'

const UUID = '([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})'

const organismeTabMeta = tabMetaFor(ORGANISME_TAB_LABELS)
const recrutementsTabMeta = tabMetaFor(RECRUTEMENT_TAB_LABELS)
const recrutementTabMeta = tabMetaFor(RECRUTEMENT_DETAIL_TAB_LABELS)
const panelTabMeta = tabMetaFor(CANDIDATURE_PANEL_TAB_LABELS)

const HomeView = () => import('@/features/home/views/HomeView.vue')

function paramsAsProps(...names: string[]) {
  return ({ params }: RouteLocationNormalized) => Object.fromEntries(names.map(name => [name, params[name]]))
}

const recrutementProps = paramsAsProps('organismeUuid', 'recrutementUuid')
const candidatureProps = paramsAsProps('organismeUuid', 'recrutementUuid', 'candidatureUuid')

function candidatureTabProps({ params }: RouteLocationNormalized) {
  return {
    candidature: {
      organismeUuid: String(params.organismeUuid),
      recrutementUuid: String(params.recrutementUuid),
      candidatureUuid: String(params.candidatureUuid),
    } satisfies CandidatureParams,
  }
}

function conversationTabProps(route: RouteLocationNormalized) {
  return {
    ...candidatureTabProps(route),
    conversationUuid: String(route.params.conversationUuid),
  }
}

function candidaturePanelRoutes({ tabs, conversations, notes }: CandidaturePanelRouteNames): RouteRecordRaw[] {
  return [
    {
      path: `candidatures/:candidatureUuid${UUID}`,
      component: () => import('@/features/candidatures/views/CandidaturePanelView.vue'),
      props: candidatureProps,
      children: [
        {
          path: '',
          name: tabs.candidature,
          component: () => import('@/features/candidatures/views/CandidatureCvView.vue'),
          props: candidatureTabProps,
          meta: panelTabMeta('candidature'),
        },
        {
          path: 'historique',
          name: tabs.historique,
          component: () => import('@/features/candidatures/views/CandidatureHistoriqueView.vue'),
          props: candidatureTabProps,
          meta: panelTabMeta('historique'),
        },
        {
          path: 'documents',
          name: tabs.documents,
          component: () => import('@/features/candidatures/views/CandidatureDocumentsView.vue'),
          props: candidatureTabProps,
          meta: panelTabMeta('documents'),
        },
        {
          path: 'notes',
          name: tabs.notes,
          component: () => import('@/features/candidatures/views/CandidatureNotesView.vue'),
          props: candidatureTabProps,
          meta: panelTabMeta('notes'),
          children: [
            {
              path: 'nouvelle',
              name: notes.create,
              component: () => import('@/features/candidatures/views/CandidatureNewNoteView.vue'),
              props: candidatureTabProps,
            },
          ],
        },
        {
          path: 'messages',
          name: tabs.messages,
          component: () => import('@/features/candidatures/views/CandidatureMessagesView.vue'),
          props: candidatureTabProps,
          meta: panelTabMeta('messages'),
          children: [
            {
              path: 'nouveau',
              name: conversations.create,
              component: () => import('@/features/messages/views/NewConversationView.vue'),
              props: route => ({ ...candidatureTabProps(route), routes: conversations satisfies ConversationRouteNames }),
            },
            {
              path: `:conversationUuid${UUID}`,
              name: conversations.conversation,
              component: () => import('@/features/messages/views/ConversationView.vue'),
              props: conversationTabProps,
            },
          ],
        },
      ],
    },
  ]
}

const recrutementRoutes: RouteRecordRaw[] = [
  {
    path: '',
    component: () => import('@/features/recrutements/views/RecrutementView.vue'),
    props: recrutementProps,
    children: [
      {
        path: '',
        component: () => import('@/features/candidatures/views/CandidaturesTabView.vue'),
        props: recrutementProps,
        meta: recrutementTabMeta('candidatures'),
        children: [
          {
            path: '',
            name: CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban,
            component: () => import('@/features/candidatures/views/CandidaturesKanbanView.vue'),
            props: recrutementProps,
            meta: { candidaturesLayout: 'kanban' },
            children: candidaturePanelRoutes(CANDIDATURE_PANEL_ROUTE_NAMES.kanban),
          },
          {
            path: 'liste',
            name: CANDIDATURES_LAYOUT_ROUTE_NAMES.liste,
            component: () => import('@/features/candidatures/views/CandidaturesListeView.vue'),
            props: candidatureProps,
            meta: { candidaturesLayout: 'liste' },
            children: candidaturePanelRoutes(CANDIDATURE_PANEL_ROUTE_NAMES.liste),
          },
        ],
      },
      {
        path: 'historique',
        name: RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.historique,
        component: () => import('@/features/recrutements/views/RecrutementHistoriqueView.vue'),
        props: true,
        meta: recrutementTabMeta('historique'),
      },
      {
        path: 'equipe',
        name: RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.equipe,
        component: () => import('@/features/equipe-recrutement/views/EquipeRecrutementView.vue'),
        props: true,
        meta: recrutementTabMeta('equipe'),
      },
    ],
  },
  {
    path: 'etapes-recrutement',
    name: RECRUTEMENT_ETAPES_ROUTE_NAME,
    component: () => import('@/features/etapes-recrutement/views/OffreEtapesRecrutementView.vue'),
    props: true,
  },
]

const organismeRoutes: RouteRecordRaw[] = [
  { path: 'accueil', name: ORGANISME_HOME_ROUTE_NAME, component: HomeView, props: true },
  {
    path: '',
    name: ORGANISME_NAV_ROUTE_NAMES.parametres,
    children: [
      {
        path: '',
        component: () => import('@/features/organismes/views/OrganismeView.vue'),
        props: true,
        children: [
          {
            path: '',
            name: ORGANISME_TAB_ROUTE_NAMES.membres,
            component: () => import('@/features/organismes/views/OrganismeAgentsView.vue'),
            props: true,
            meta: organismeTabMeta('membres'),
          },
          {
            path: 'etapes',
            name: ORGANISME_TAB_ROUTE_NAMES.etapes,
            component: () => import('@/features/etapes-recrutement/views/OrganismeEtapesView.vue'),
            props: true,
            meta: organismeTabMeta('etapes'),
          },
          {
            path: 'etiquettes',
            name: ORGANISME_TAB_ROUTE_NAMES.tags,
            component: () => import('@/features/tags/views/TagsView.vue'),
            props: true,
            meta: organismeTabMeta('tags'),
          },
          {
            path: 'historique',
            name: ORGANISME_TAB_ROUTE_NAMES.historique,
            component: () => import('@/features/organismes/views/OrganismeHistoriqueView.vue'),
            props: true,
            meta: organismeTabMeta('historique'),
          },
        ],
      },
    ],
  },
  {
    path: 'recrutements',
    name: ORGANISME_NAV_ROUTE_NAMES.recrutements,
    children: [
      {
        path: '',
        component: () => import('@/features/recrutements/views/RecrutementsView.vue'),
        props: true,
        children: [
          {
            path: '',
            name: RECRUTEMENTS_TAB_ROUTE_NAMES.actifs,
            component: () => import('@/features/recrutements/views/RecrutementsActifsView.vue'),
            props: true,
            meta: recrutementsTabMeta('actifs'),
          },
          {
            path: 'archives',
            name: RECRUTEMENTS_TAB_ROUTE_NAMES.archives,
            component: () => import('@/features/recrutements/views/RecrutementsArchivesView.vue'),
            props: true,
            meta: recrutementsTabMeta('archives'),
          },
        ],
      },
      { path: `:recrutementUuid${UUID}`, children: recrutementRoutes },
    ],
  },
]

export const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: HOME_ROUTE_NAME,
    component: HomeView,
    beforeEnter: redirectHome,
  },
  {
    path: '/organismes',
    name: ORGANISMES_ROUTE_NAME,
    component: () => import('@/features/organismes/views/GestionOrganismesView.vue'),
  },
  {
    path: `/organismes/:organismeUuid${UUID}`,
    children: organismeRoutes,
  },
  {
    path: '/:pathMatch(.*)*',
    name: NOT_FOUND_ROUTE_NAME,
    component: () => import('@/views/NotFoundView.vue'),
  },
]
