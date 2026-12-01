import type { RequestHandler } from 'msw'
import type { CandidatureListe } from '@/features/candidatures/types'
import {
  CANDIDATURE_LISTE,
  ETAPE_ENTRETIEN,
  ETAPE_RECEPTION,
  ORGANISME_UUID,
  RECRUTEMENT_DETAIL,
  RECRUTEMENT_UUID,
  USER_ORGANISME,
} from '@/test/fixtures/candidatures'
import { TAG_SENIOR, TAG_TO_RECALL } from '@/test/fixtures/tags'
import { makeUser } from '@/test/fixtures/utilisateur'
import { agentsHandlers } from '@/test/handlers/agents'
import { candidaturesHandlers } from '@/test/handlers/candidatures'
import { equipeRecrutementHandlers } from '@/test/handlers/equipe-recrutement'
import { etapesRecrutementHandlers } from '@/test/handlers/etapes-recrutement'
import { http } from '@/test/handlers/http'
import { messagesHandlers } from '@/test/handlers/messages'
import { organismesHandlers } from '@/test/handlers/organismes'
import { recrutementDetail, recrutementsHandlers } from '@/test/handlers/recrutements'
import { tagsHandlers } from '@/test/handlers/tags'

export const KANBAN_ROUTE = `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}`

const LISTE = '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/liste'
const ETAPE = '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/etape'

const DAY = 86_400_000

const CANDIDATS: [prenom: string, nom: string, etapeUuid: string][] = [
  ['Camille', 'Bernard', ETAPE_RECEPTION],
  ['Thomas', 'Leroy', ETAPE_RECEPTION],
  ['Inès', 'Moreau', ETAPE_RECEPTION],
  ['Julien', 'Garnier', ETAPE_RECEPTION],
  ['Sarah', 'Lefèvre', ETAPE_RECEPTION],
  ['Mathieu', 'Roux', ETAPE_RECEPTION],
  ['Nadia', 'Benali', ETAPE_RECEPTION],
  ['Paul', 'Girard', ETAPE_ENTRETIEN],
  ['Élise', 'Fontaine', ETAPE_ENTRETIEN],
]

function etapeOf(etapeUuid: string): CandidatureListe['etape'] {
  const { uuid, nom, categorie } = CANDIDATURE_LISTE.etapes.find(etape => etape.uuid === etapeUuid)!
  return { uuid, nom, categorie }
}

function demoCandidatures(): CandidatureListe[] {
  return CANDIDATS.map(([prenom, nom, etapeUuid], index) => {
    const id = String(index + 1).padStart(12, '0')
    return {
      uuid: `dddddddd-0003-0003-0003-${id}`,
      date_soumission: new Date(Date.now() - (index + 2) * DAY).toISOString(),
      date_derniere_activite: new Date(Date.now() - (index + 1) * DAY).toISOString(),
      unread_conversations: index === 3 ? 1 : 0,
      tags: index === 0 ? [TAG_TO_RECALL, TAG_SENIOR] : index === 4 ? [TAG_SENIOR] : [],
      candidat: { uuid: `eeeeeeee-0003-0003-0003-${id}`, nom, prenom },
      etape: etapeOf(etapeUuid),
    }
  })
}

export function kanbanHandlers(): RequestHandler[] {
  let candidatures = demoCandidatures()

  return [
    http.get('/utilisateur/me', ({ response }) => response(200).json(makeUser([USER_ORGANISME]))),
    recrutementDetail({ ...RECRUTEMENT_DETAIL, intitule: 'Responsable des ressources humaines' }),
    http.get(LISTE, ({ response }) => response(200).json({ ...CANDIDATURE_LISTE, count: candidatures.length, results: candidatures })),
    http.patch(ETAPE, async ({ request, response }) => {
      const payload = await request.json()
      const moved = (payload?.candidatures ?? []).map(({ candidature_uuid }) => candidature_uuid)
      const etape = etapeOf(payload!.etape_cible_uuid!)
      candidatures = candidatures.map(candidature => moved.includes(candidature.uuid) ? { ...candidature, etape } : candidature)
      return response(200).json({ reussites: moved, echecs: [] })
    }),
    ...agentsHandlers,
    ...candidaturesHandlers,
    ...equipeRecrutementHandlers,
    ...etapesRecrutementHandlers,
    ...messagesHandlers,
    ...organismesHandlers,
    ...recrutementsHandlers,
    ...tagsHandlers,
  ]
}
