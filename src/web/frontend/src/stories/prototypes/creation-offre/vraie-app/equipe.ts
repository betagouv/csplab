// Équipe d'un recrutement (ticket betagouv/csplab#1888, Alice, 17/12/2026) : une seule entrée « Modifier le
// rôle » dans le menu « … », pour le rôle et l'étiquette. Le menu du tableau est remplacé le temps que l'écran est
// affiché ; le code de l'application n'est pas modifié.
import type { components } from '@/types/api'
import { ref } from 'vue'

import { createRequest } from '@/composables/ui/useRequest'
// eslint-disable-next-line no-restricted-imports -- proto : remplace le menu « … » du tableau, voir plus haut
import { EQUIPE_RECRUTEMENT_ACTIONS_COLUMN } from '@/features/equipe-recrutement/columns'
import MembreActionsProto from './MembreActionsProto.vue'

export type Membre = components['schemas']['RecrutementAgent']

export const MODIFIER_ROLE = 'Modifier le rôle'

/** Choix du rôle : tableau comparatif du proto, ou boutons radio du panneau existant de l'application (ticket #1888). */
export const choixRole = ref<'tableau' | 'boutons'>('tableau')

/** Membre dont on modifie le rôle ou l'étiquette. */
export const modification = createRequest<Membre>()

export function remplacerMenu(): () => void {
  const origine = EQUIPE_RECRUTEMENT_ACTIONS_COLUMN.cellComponent
  EQUIPE_RECRUTEMENT_ACTIONS_COLUMN.cellComponent = MembreActionsProto
  return () => {
    EQUIPE_RECRUTEMENT_ACTIONS_COLUMN.cellComponent = origine
    modification.clear()
  }
}
