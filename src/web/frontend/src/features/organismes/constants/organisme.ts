import type { OffreRole, Role, Versant } from '../types'
import type { CspRadioGroupOption } from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import { ORGANISME_ROLE_LABELS } from '@/features/agents/constants/agent'

export const VERSANT_LABELS: Record<Versant, string> = {
  FPE: 'Fonction Publique d\'État',
  FPT: 'Fonction Publique Territoriale',
  FPH: 'Fonction Publique Hospitalière',
}

export const SIRET_LENGTH = 14

export const SEARCH_MIN_LENGTH = 3
export const SEARCH_DEBOUNCE_MS = 300

export const ORGANISMES_PAGE_SIZE = 200

export const ESPACE_ADMINISTRATEUR_LABEL = 'Espace administrateur'
export const ORGANISME_LABEL = 'Organisme'

export const ROLE_FIELD_LABEL = 'Rôle dans l\'organisme'

export const ROLE_OPTIONS: (CspRadioGroupOption & { value: Role })[] = [
  {
    value: 'superviseur',
    label: ORGANISME_ROLE_LABELS.superviseur,
    hint: 'A tous les droits sur l\'organisme.',
  },
  {
    value: 'agent',
    label: ORGANISME_ROLE_LABELS.agent,
    hint: 'Participe aux recrutements auxquels il est rattaché.',
  },
]

export type PermissionGrant = boolean | string

export const ROLE_PERMISSIONS: { label: string, grants: Record<Role, PermissionGrant> }[] = [
  { label: 'Accéder à l\'espace de l\'organisme', grants: { superviseur: true, agent: true } },
  { label: 'Participer aux recrutements auxquels il est rattaché', grants: { superviseur: true, agent: true } },
  { label: 'Inviter des utilisateurs', grants: { superviseur: true, agent: false } },
  { label: 'Attribuer les responsables des recrutements', grants: { superviseur: true, agent: false } },
  { label: 'Paramétrer l\'organisme (étapes, étiquettes)', grants: { superviseur: true, agent: false } },
]

export const OFFRE_ROLE_OPTIONS: CspRadioGroupOption<OffreRole>[] = [
  { value: 'lecteur', label: 'Lecture seule' },
  { value: 'redacteur', label: 'Rédiger les offres' },
  { value: 'publicateur', label: 'Rédiger et publier les offres' },
]

export const OFFRE_ROLE_GRANTS: Record<OffreRole, PermissionGrant> = {
  lecteur: 'Lecture seule',
  redacteur: 'Rédaction uniquement',
  publicateur: true,
}

export const ORGANISME_TAB_LABELS = {
  membres: 'Comptes utilisateurs',
  etapes: 'Étapes de recrutement',
  tags: 'Étiquettes',
  historique: 'Historique d\'activité',
} as const

export const ORGANISME_TAB_ICONS = {
  membres: 'ri:group-line',
  etapes: 'ri:route-line',
  tags: 'ri:price-tag-3-line',
  historique: 'ri:history-line',
} as const

export type OrganismeTabKey = keyof typeof ORGANISME_TAB_LABELS
