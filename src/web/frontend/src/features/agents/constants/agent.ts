import type { components } from '@/types/api'

export const RECRUTEMENT_ROLE_LABELS: Record<components['schemas']['RecrutementRoleEnum'], string> = {
  responsable: 'Responsable',
  recruteur: 'Recruteur',
  contributeur: 'Contributeur',
}
