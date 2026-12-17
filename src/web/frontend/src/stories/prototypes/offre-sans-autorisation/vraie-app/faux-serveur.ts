// « Faux serveur » des vrais écrans dans Storybook : les appels de l'application (`/recruteur/…`, `/utilisateur/…`)
// sont interceptés et servis par des gestionnaires Mock Service Worker, sans service worker ni réglage de Storybook.
// Les gestionnaires du proto passent d'abord (recrutements tirés des offres), puis ceux des tests de l'application.

import type { RequestHandler } from 'msw'
import type { components } from '@/types/api'
import { getResponse, http, HttpResponse } from 'msw'
import { agentsHandlers } from '@/test/handlers/agents'
import { candidaturesHandlers } from '@/test/handlers/candidatures'
import { equipeRecrutementHandlers } from '@/test/handlers/equipe-recrutement'
import { etapesRecrutementHandlers } from '@/test/handlers/etapes-recrutement'
import { messagesHandlers } from '@/test/handlers/messages'
import { organismesHandlers } from '@/test/handlers/organismes'
import { recrutementsHandlers } from '@/test/handlers/recrutements'
import { tagsHandlers } from '@/test/handlers/tags'
import { candidaturesDe, changerEtape, changerEtiquette, detailCandidature, ETAPES, ETIQUETTES } from './candidatures'
import { agentsOrganisme, ajouterAgent, changerRole, offreDe, organismeDetail, rechercherAgent, recrutementDetail, recrutementsActifs, recrutementsArchives, utilisateur } from './donnees'
import { ajouterMembre, equipeDe, ETIQUETTES_MEMBRES, modifierMembre } from './membres'

type ChangementMembre = components['schemas']['RecrutementAgentRole']

const RECRUTEMENTS = '/recruteur/organismes/:organisme/recrutements'

const handlersProto: RequestHandler[] = [
  http.get('/utilisateur/me', () => HttpResponse.json(utilisateur())),
  // Paramètres de l'organisme (Alice, 01/12/2026) : l'organisme et ses membres du proto.
  http.get('/recruteur/organismes/:organisme/parametres/agents', () => HttpResponse.json(agentsOrganisme())),
  http.get('/recruteur/organismes/:organisme/parametres/agents/recherche', ({ request }) =>
    HttpResponse.json(rechercherAgent(new URL(request.url).searchParams.get('email') ?? ''))),
  http.post('/recruteur/organismes/:organisme/parametres/agents', async ({ request }) => {
    const corps = await request.json() as { agent_id: string, role: string }
    const agent = ajouterAgent(corps.agent_id, corps.role)
    return agent ? HttpResponse.json(agent, { status: 201 }) : new HttpResponse(null, { status: 409 })
  }),
  http.put('/recruteur/organismes/:organisme/parametres/agents', async ({ request }) => {
    const corps = await request.json() as { agent_id: string, role: string }
    const agent = changerRole(corps.agent_id, corps.role)
    return agent ? HttpResponse.json(agent) : undefined
  }),
  http.get('/recruteur/organismes/:organisme', ({ params }) => (params.organisme === 'recherche' ? undefined : HttpResponse.json(organismeDetail()))),
  http.get(`${RECRUTEMENTS}/actifs`, () => {
    const results = recrutementsActifs()
    return HttpResponse.json({ count: results.length, next: null, previous: null, results })
  }),
  http.get(`${RECRUTEMENTS}/archives`, () => {
    const results = recrutementsArchives()
    return HttpResponse.json({ count: results.length, next: null, previous: null, results })
  }),
  http.get(`${RECRUTEMENTS}/:recrutement/liste`, ({ params }) => {
    const o = offreDe(String(params.recrutement))
    if (!o) {
      return undefined
    }
    const results = candidaturesDe(String(params.recrutement), o)
    return HttpResponse.json({ count: results.length, next: null, previous: null, results, etapes: ETAPES })
  }),
  http.patch(`${RECRUTEMENTS}/:recrutement/candidatures/etape`, async ({ request }) => {
    const corps = await request.json() as { etape_cible_uuid?: string, candidatures?: { candidature_uuid: string }[] }
    const reussites = changerEtape(corps.etape_cible_uuid ?? '', (corps.candidatures ?? []).map(c => c.candidature_uuid))
    return HttpResponse.json({ reussites, echecs: [] })
  }),
  // Étiquettes : celles du proto, gardées sur la candidature (la réponse vient des gestionnaires de test).
  http.get('/recruteur/organismes/:organisme/parametres/tags', () => {
    const results = [...ETIQUETTES, ...ETIQUETTES_MEMBRES]
    return HttpResponse.json({ count: results.length, results })
  }),
  // Équipe d'un recrutement (ticket betagouv/csplab#1888) : rôle et étiquette de chaque membre.
  http.get(`${RECRUTEMENTS}/:recrutement/parametres/agents`, ({ params }) => {
    const results = equipeDe(String(params.recrutement))
    return HttpResponse.json({ count: results.length, results })
  }),
  http.post(`${RECRUTEMENTS}/:recrutement/parametres/agents`, async ({ params, request }) => {
    const corps = await request.clone().json() as ChangementMembre
    const membre = ajouterMembre(String(params.recrutement), corps.agent_id, corps.recrutement_role)
    return membre ? HttpResponse.json(membre, { status: 201 }) : undefined
  }),
  http.put(`${RECRUTEMENTS}/:recrutement/parametres/agents`, async ({ params, request }) => {
    const corps = await request.clone().json() as ChangementMembre
    modifierMembre(String(params.recrutement), corps.agent_id, corps.date_revocation_recrutement ? 'retirer' : { recrutement_role: corps.recrutement_role })
    return undefined
  }),
  http.post(`${RECRUTEMENTS}/:recrutement/agents/:agent/tags`, async ({ params, request }) => {
    const { tag_uuid } = await request.clone().json() as { tag_uuid: string }
    modifierMembre(String(params.recrutement), String(params.agent), { tags: ETIQUETTES_MEMBRES.filter(t => t.uuid === tag_uuid) })
    return undefined
  }),
  http.delete(`${RECRUTEMENTS}/:recrutement/agents/:agent/tags/:tag`, ({ params }) => {
    modifierMembre(String(params.recrutement), String(params.agent), { tags: [] })
    return undefined
  }),
  http.post(`${RECRUTEMENTS}/:recrutement/candidatures/:candidature/tags`, async ({ params, request }) => {
    changerEtiquette(String(params.candidature), (await request.clone().json() as { tag_uuid: string }).tag_uuid, true)
    return undefined
  }),
  http.delete(`${RECRUTEMENTS}/:recrutement/candidatures/:candidature/tags/:tag`, ({ params }) => {
    changerEtiquette(String(params.candidature), String(params.tag), false)
    return undefined
  }),
  http.get(`${RECRUTEMENTS}/:recrutement/candidatures/:candidature`, ({ params }) => {
    const detail = detailCandidature(String(params.candidature))
    return detail ? HttpResponse.json(detail) : undefined
  }),
  http.get(`${RECRUTEMENTS}/:recrutement`, ({ params }) => {
    const detail = recrutementDetail(String(params.recrutement))
    return detail ? HttpResponse.json(detail) : undefined
  }),
]

const HANDLERS: RequestHandler[] = [
  ...handlersProto,
  ...agentsHandlers,
  ...candidaturesHandlers,
  ...equipeRecrutementHandlers,
  ...etapesRecrutementHandlers,
  ...messagesHandlers,
  ...organismesHandlers,
  ...recrutementsHandlers,
  ...tagsHandlers,
] as RequestHandler[]

const API = /^\/(?:recruteur|utilisateur)\//

let installe = false

export function installerFauxServeur(): void {
  if (installe) {
    return
  }
  installe = true
  const fetchOrigine = globalThis.fetch.bind(globalThis)
  globalThis.fetch = async (input, init) => {
    const requete = new Request(input, init)
    if (!API.test(new URL(requete.url).pathname)) {
      return fetchOrigine(input, init)
    }
    const reponse = await getResponse(HANDLERS, requete)
    return reponse ?? new Response(null, { status: 404 })
  }
}
