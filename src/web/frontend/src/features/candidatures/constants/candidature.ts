export const CANDIDATURE_PANEL_TAB_LABELS = {
  candidature: 'Candidature',
  historique: 'Historique d\'activité',
  documents: 'Documents',
  notes: 'Notes',
  messages: 'Messages',
} as const

export type CandidaturePanelTabKey = keyof typeof CANDIDATURE_PANEL_TAB_LABELS

export const CANDIDATURE_PANEL_TAB_ICONS = {
  candidature: 'ri:user-line',
  historique: 'ri:history-line',
  documents: 'ri:file-list-line',
  notes: 'ri:sticky-note-line',
  messages: 'ri:question-answer-line',
} as const satisfies Record<CandidaturePanelTabKey, string>

export const TYPE_DOCUMENT_LABELS = {
  cv: 'Curriculum vitae',
  lettre_motivation: 'Lettre de motivation',
  piece_justificative: 'Pièce justificative',
  autre: 'Autre document',
} as const

export const LATEST_ACTIVITES_LIMIT = 3

export const ACTIVITIES_EMPTY_TITLE = 'La candidature n\'a aucune activité'

export type SentWithinDays = '7' | '30'

export const SENT_WITHIN_LABELS: Record<SentWithinDays, string> = {
  7: '7 derniers jours',
  30: '30 derniers jours',
}

export const NO_MATCH_LABEL = 'Aucune candidature ne correspond à vos filtres.'
