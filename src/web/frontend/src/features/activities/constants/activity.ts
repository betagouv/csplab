import type { ActivityEventName } from '../types'
import type { components } from '@/types/api'

export const ACTIVITIES_PAGE_SIZE = 50

const CANDIDATURE_ETAPE_ICON = 'ri:arrow-left-right-line'
const MESSAGE_ICON = 'ri:message-2-line'
const NOTE_ICON = 'ri:draft-line'
const TAG_ICON = 'ri:bookmark-line'
const TEAM_ICON = 'ri:group-line'
const SETTINGS_ICON = 'ri:settings-3-line'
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
  OrganismeCree: ADDED_ICON,
  OrganismeModifie: EDITED_ICON,
  OrganismeEtapesInitialises: ADDED_ICON,
  AgentOrganismeRoleAttache: 'ri:user-add-line',
  AgentOrganismeRoleModifie: EDITED_ICON,
  AgentOrganismeRoleRevoque: REMOVED_ICON,
  TagCree: ADDED_ICON,
  TagModifie: EDITED_ICON,
  TagSupprime: REMOVED_ICON,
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
