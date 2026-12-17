import type { ActivityEventName } from '../types'
import type { components } from '@/types/api'

export const ACTIVITIES_PAGE_SIZE = 50

const CANDIDATURE_ETAPE_ICON = 'ri:arrow-left-right-line'
const MESSAGE_ICON = 'ri:message-2-line'
const NOTE_ICON = 'ri:draft-line'
const TAG_ICON = 'ri:bookmark-line'
const ADDED_ICON = 'ri:add-line'
const EDITED_ICON = 'ri:edit-line'
const REMOVED_ICON = 'ri:delete-bin-line'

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
  AgentRecrutementAjoute: 'ri:user-add-line',
  AgentRecrutementReintegre: 'ri:user-add-line',
  AgentRecrutementModifie: EDITED_ICON,
  AgentRecrutementRoleModifie: EDITED_ICON,
  AgentRecrutementRevoque: REMOVED_ICON,
  AgentRecrutementEtiquettePosee: ADDED_ICON,
  AgentRecrutementEtiquetteRetiree: REMOVED_ICON,
  EtapeAjoutee: ADDED_ICON,
  EtapeSupprimee: REMOVED_ICON,
  EtapeReordonnee: 'ri:arrow-up-down-line',
  EtapeRenommee: EDITED_ICON,
  RecrutementEtapesReinitialisees: 'ri:restart-line',
}

export const DEFAULT_ACTIVITY_ICON = 'ri:history-line'

export const DEFAULT_ACTIVITY_PHRASE = 'a effectué une action'

type Role = components['schemas']['RecrutementRoleEnum'] | components['schemas']['RoleEnum']

export const ROLE_LABELS: Partial<Record<string, string>> = {
  responsable: 'Responsable',
  recruteur: 'Recruteur',
  contributeur: 'Contributeur',
  superviseur: 'Superviseur',
  agent: 'Agent',
} satisfies Record<Role, string>
