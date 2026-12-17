import type { MembreEquipe } from '@/features/equipe-recrutement/types'
import { AGENT_UUID, NOUVEL_AGENT } from './agents'

export const RECRUTEMENT_UUID = 'aaaaaaaa-0001-0001-0001-000000000001'

export const MEMBRE_EQUIPE: MembreEquipe = {
  uuid: AGENT_UUID,
  nom: 'Dupont',
  prenom: 'Jeanne',
  poste: 'Responsable recrutement',
  email: 'jeanne.dupont@example.gouv.fr',
  pending: false,
  recrutement_role: 'recruteur',
  tags: [],
  authorized_actions: ['update_recrutement_agent', 'revoke_recrutement_agent'],
}

export const SECOND_MEMBRE_EQUIPE: MembreEquipe = {
  uuid: NOUVEL_AGENT.uuid,
  nom: NOUVEL_AGENT.nom,
  prenom: NOUVEL_AGENT.prenom,
  poste: NOUVEL_AGENT.intitule_poste,
  email: NOUVEL_AGENT.email,
  pending: false,
  recrutement_role: 'recruteur',
  tags: [],
  authorized_actions: ['update_recrutement_agent', 'revoke_recrutement_agent'],
}

export const EQUIPE: MembreEquipe[] = [MEMBRE_EQUIPE]
