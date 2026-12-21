// Équipe des recrutements de la démo : les changements de rôle et d'étiquette sont gardés le temps de la session.
import type { Membre } from './equipe'
import type { components } from '@/types/api'
import { MEMBRE_EQUIPE } from '@/test/fixtures/equipe'
import { agentsOrganisme } from './donnees'

type Etiquette = components['schemas']['TagDetail']

/** Étiquettes de l'organisme pour les membres d'une équipe de recrutement. */
export const ETIQUETTES_MEMBRES: Etiquette[] = ([
  ['Service des ressources humaines', 'bleu'],
  ['Service recruteur', 'vert'],
  ['Membre du jury', 'violet'],
  ['Expert du métier', 'orange'],
] as const).map(([name, color], i) => ({ uuid: `aaaaaaaa-0003-4001-8001-${String(i + 1).padStart(12, '0')}`, name, color, category: 'recrutement_agent' as const, usage_count: 0 }))

const equipes = new Map<string, Membre[]>()

function membreDe(uuid: string, role: Membre['recrutement_role']): Membre | undefined {
  const a = agentsOrganisme().find(x => x.uuid === uuid)
  return a && { uuid: a.uuid, nom: a.nom, prenom: a.prenom, poste: a.poste, email: a.email, pending: a.pending, recrutement_role: role, tags: [], authorized_actions: MEMBRE_EQUIPE.authorized_actions }
}

export function equipeDe(recrutement: string): Membre[] {
  let equipe = equipes.get(recrutement)
  if (!equipe) {
    const [premier, second] = agentsOrganisme()
    equipe = [
      premier && membreDe(premier.uuid, 'responsable'),
      { ...MEMBRE_EQUIPE, tags: [ETIQUETTES_MEMBRES[0]!] },
      second && membreDe(second.uuid, 'contributeur'),
    ].filter(m => m !== undefined)
    equipes.set(recrutement, equipe)
  }
  return equipe
}

export function ajouterMembre(recrutement: string, uuid: string, role: Membre['recrutement_role']): Membre | undefined {
  const membre = membreDe(uuid, role)
  if (membre) {
    equipes.set(recrutement, [...equipeDe(recrutement), membre])
  }
  return membre
}

export function modifierMembre(recrutement: string, uuid: string, changement: Partial<Membre> | 'retirer'): void {
  equipes.set(recrutement, equipeDe(recrutement).flatMap(m => (m.uuid !== uuid ? [m] : changement === 'retirer' ? [] : [{ ...m, ...changement }])))
}
