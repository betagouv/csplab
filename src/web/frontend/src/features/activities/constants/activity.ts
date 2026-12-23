import type { ActivityChangedField, ActivityEventName, ActivityEventType } from '../types'
import { ORGANISME_ROLE_LABELS, RECRUTEMENT_ROLE_LABELS } from '@/features/agents/constants/agent'

export const ACTIVITIES_PAGE_SIZE = 50

const CANDIDATURE_ETAPE_ICON = 'ri:arrow-left-right-line'
const MESSAGE_ICON = 'ri:message-2-line'
const NOTE_ICON = 'ri:draft-line'
const TAG_ICON = 'ri:bookmark-line'
const TEAM_ICON = 'ri:group-line'
const SETTINGS_ICON = 'ri:settings-3-line'
const ORGANISME_ICON = 'ri:government-line'

export const ACTIVITY_ICONS: Partial<Record<ActivityEventName, string>> = {
  CandidatureEtapeModifiee: CANDIDATURE_ETAPE_ICON,
  MotifRefusModifie: CANDIDATURE_ETAPE_ICON,
  ConversationCreee: MESSAGE_ICON,
  MessageCree: MESSAGE_ICON,
  NoteAjoutee: NOTE_ICON,
  NoteEditee: NOTE_ICON,
  NoteSupprimee: NOTE_ICON,
  NotePartagee: NOTE_ICON,
  NoteUnshared: NOTE_ICON,
  DocumentAjoute: NOTE_ICON,
  CandidatureEtiquettePosee: TAG_ICON,
  CandidatureEtiquetteRetiree: TAG_ICON,
  NoteEtiquettePosee: TAG_ICON,
  NoteEtiquetteRetiree: TAG_ICON,
  AgentRecrutementAjoute: TEAM_ICON,
  AgentRecrutementReintegre: TEAM_ICON,
  AgentRecrutementModifie: TEAM_ICON,
  AgentRecrutementRoleModifie: TEAM_ICON,
  AgentRecrutementRevoque: TEAM_ICON,
  AgentRecrutementEtiquettePosee: TAG_ICON,
  AgentRecrutementEtiquetteRetiree: TAG_ICON,
  EtapeAjoutee: SETTINGS_ICON,
  EtapeSupprimee: SETTINGS_ICON,
  EtapeReordonnee: SETTINGS_ICON,
  EtapeRenommee: SETTINGS_ICON,
  RecrutementEtapesReinitialisees: SETTINGS_ICON,
  OrganismeCree: ORGANISME_ICON,
  OrganismeModifie: ORGANISME_ICON,
  OrganismeEtapesInitialises: SETTINGS_ICON,
  AgentOrganismeRoleAttache: TEAM_ICON,
  AgentOrganismeRoleModifie: TEAM_ICON,
  AgentOrganismeRoleRevoque: TEAM_ICON,
  TagCree: TAG_ICON,
  TagModifie: TAG_ICON,
  TagSupprime: TAG_ICON,
}

export const EVENT_TYPE_LABELS: Record<ActivityEventType, string> = {
  candidature_etapes: 'Étapes des candidatures',
  messages: 'Messages',
  notes_documents: 'Notes et documents',
  tags: 'Étiquettes',
  members: 'Membres et accès',
  settings: 'Paramétrage',
}

export const RECRUTEMENT_EVENT_TYPES = Object.keys(EVENT_TYPE_LABELS) as ActivityEventType[]

export const ORGANISME_EVENT_TYPES: ActivityEventType[] = ['tags', 'members', 'settings']

export const DEFAULT_ACTIVITY_ICON = 'ri:history-line'

export const DEFAULT_ACTIVITY_PHRASE = 'a effectué une action'

export const CHANGED_FIELD_LABELS: Record<ActivityChangedField, string> = {
  nom: 'nom',
  versant: 'versant',
  gestion_ats: 'gestion des candidatures sur l\'outil',
}

export const ROLE_LABELS: Partial<Record<string, string>> = { ...RECRUTEMENT_ROLE_LABELS, ...ORGANISME_ROLE_LABELS }
