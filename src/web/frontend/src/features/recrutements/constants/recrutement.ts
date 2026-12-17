import type { RecrutementKey } from '../types'

export const RECRUTEMENT_TAB_LABELS = {
  actifs: 'Recrutements en cours',
  archives: 'Recrutements terminés',
} as const satisfies Record<RecrutementKey, string>

export const RECRUTEMENT_TAB_ICONS = {
  actifs: 'ri:briefcase-line',
  archives: 'ri:archive-line',
} as const satisfies Record<RecrutementKey, string>

export const RECRUTEMENT_DETAIL_TAB_LABELS = {
  candidatures: 'Candidatures',
  historique: 'Historique d\'activité',
  equipe: 'Équipe de recrutement',
} as const

export type RecrutementDetailTabKey = keyof typeof RECRUTEMENT_DETAIL_TAB_LABELS

export const RECRUTEMENT_DETAIL_TAB_ICONS = {
  candidatures: 'ri:group-line',
  historique: 'ri:history-line',
  equipe: 'ri:team-line',
} as const satisfies Record<RecrutementDetailTabKey, string>
