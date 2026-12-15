import type { AgentSummary } from '@/features/agents/types'
import type { RecrutementsActifs, RecrutementsArchives } from '@/features/recrutements/types'

export function responsable(prenom: string, nom: string): AgentSummary {
  const email = `${prenom}.${nom}@example.gouv.fr`.toLowerCase()
  return { uuid: `agent-${email}`, prenom, nom, email, pending: false }
}

export function invitation(email: string): AgentSummary {
  return { uuid: `agent-${email}`, prenom: '', nom: '', email, pending: true }
}

function daysAgo(days: number): string {
  const date = new Date()
  date.setHours(12, 0, 0, 0)
  date.setDate(date.getDate() - days)
  return date.toISOString()
}

export const RECRUTEMENTS_ACTIFS: RecrutementsActifs[] = [
  {
    uuid: 'rec-1',
    intitule: 'Chargé·e de mission numérique',
    reference_csp: 'REF-001',
    unread_conversations: 0,
    responsables: [responsable('Camille', 'Durand')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TITULAIRE_CONTRACTUEL',
    date_publication: daysAgo(1),
    derniere_activite: daysAgo(0),
    candidatures: { total: 24, a_traiter: 12, en_cours: 2 },
  },
  {
    uuid: 'rec-2',
    intitule: 'Gestionnaire de paie',
    reference_csp: 'REF-002',
    unread_conversations: 0,
    responsables: [responsable('Léa', 'Martin')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TITULAIRE_CONTRACTUEL',
    date_publication: daysAgo(1),
    derniere_activite: daysAgo(0),
    candidatures: { total: 24, a_traiter: 12, en_cours: 2 },
  },
  {
    uuid: 'rec-3',
    intitule: 'Développeur·se back-end',
    reference_csp: 'REF-003',
    unread_conversations: 0,
    responsables: [responsable('Hugo', 'Bernard')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'CONTRACTUEL',
    date_publication: daysAgo(2),
    derniere_activite: daysAgo(2),
    candidatures: { total: 24, a_traiter: 12, en_cours: 2 },
  },
  {
    uuid: 'rec-4',
    intitule: 'Apprenti·e communication',
    reference_csp: 'REF-004',
    unread_conversations: 0,
    responsables: [responsable('Sofia', 'Petit')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'CONTRACTUEL',
    date_publication: daysAgo(2),
    derniere_activite: daysAgo(2),
    candidatures: { total: 24, a_traiter: 12, en_cours: 2 },
  },
  {
    uuid: 'rec-5',
    intitule: 'Assistant·e administratif·ve',
    reference_csp: 'REF-005',
    unread_conversations: 0,
    responsables: [responsable('Camille', 'Durand'), responsable('Léa', 'Martin')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TITULAIRE_CONTRACTUEL',
    date_publication: daysAgo(2),
    derniere_activite: daysAgo(2),
    candidatures: { total: 24, a_traiter: 12, en_cours: 2 },
  },
  {
    uuid: 'rec-6',
    intitule: 'Agent·e d’accueil',
    reference_csp: 'REF-006',
    unread_conversations: 0,
    responsables: [responsable('Léa', 'Martin')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TERRITORIAL',
    date_publication: daysAgo(22),
    derniere_activite: daysAgo(3),
    candidatures: { total: null, a_traiter: null, en_cours: null },
  },
]

export const RECRUTEMENTS_ARCHIVES: RecrutementsArchives[] = [
  {
    uuid: 'arch-1',
    intitule: 'Chef·fe de projet SI',
    reference_csp: 'REF-101',
    unread_conversations: 0,
    responsables: [responsable('Hugo', 'Bernard')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TITULAIRE_CONTRACTUEL',
    date_archivage: daysAgo(120),
    finalise: true,
    recrute: 'Nadia Lefèvre',
    candidatures: { total: 18 },
  },
  {
    uuid: 'arch-2',
    intitule: 'Juriste droit public',
    reference_csp: 'REF-102',
    unread_conversations: 0,
    responsables: [responsable('Sofia', 'Petit')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TITULAIRE_CONTRACTUEL',
    date_archivage: daysAgo(110),
    finalise: false,
    recrute: null,
    candidatures: { total: 7 },
  },
  {
    uuid: 'arch-3',
    intitule: 'Technicien·ne support',
    reference_csp: 'REF-103',
    unread_conversations: 0,
    responsables: [responsable('Camille', 'Durand')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TITULAIRE_CONTRACTUEL',
    date_archivage: daysAgo(100),
    finalise: true,
    recrute: 'Yanis Moreau',
    candidatures: { total: 5 },
  },
]
