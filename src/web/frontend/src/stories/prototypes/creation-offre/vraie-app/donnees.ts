// Données que le « faux serveur » sert aux vrais écrans de l'application : les recrutements viennent des offres
// du proto (une offre publiée avec candidatures dans l'outil devient un recrutement). Le reste (candidatures,
// étapes, équipe, étiquettes, messages) vient des données fictives des tests de l'application (`src/test/fixtures`).

import type { Offre } from '../variants/mvp/store'
import type { Utilisateur } from '@/api/utilisateur'
import type { components } from '@/types/api'
import { RECRUTEMENT_DETAIL } from '@/test/fixtures/candidatures'
import { personneDe } from '../shared/personnes'
import { compte, dateTri, db, UTILISATEUR } from '../variants/mvp/store'
import { referenceCsp } from '../variants/mvp/suivi'
import { candidaturesDe, ETAPES } from './candidatures'
import { roleDe } from './roles'

type AgentSummary = components['schemas']['AgentSummary']
type RecrutementsActifs = components['schemas']['RecrutementsActifs']
type RecrutementsArchives = components['schemas']['RecrutementsArchives']
type RecrutementDetail = components['schemas']['RecrutementDetail']

export const ORGANISME_UUID = 'd0e0a100-0000-4000-8000-000000000001'

/** Toutes les actions : l'utilisatrice du proto est responsable de ses recrutements. */
const ACTIONS: Utilisateur['authorized_actions'] = [
  'get_organisme',
  'initialize_organisme_steps',
  'update_organisme_steps',
  'list_recrutements',
  'get_recrutement',
  'get_candidature',
  'change_etape_candidatures',
  'update_motif_refus',
  'get_recrutement_etapes',
  'update_recrutement_etapes',
  'init_recrutement_etapes',
  'list_organisme_agents',
  'search_agent',
  'attach_organisme_agent',
  'update_organisme_agent',
  'revoke_organisme_agent',
  'create_agent',
  'list_recrutement_agents',
  'add_recrutement_agent',
  'update_recrutement_agent',
  'revoke_recrutement_agent',
  'grant_recrutement_responsable',
  'set_recrutements_responsable',
  'get_motifs_refus',
  'read_document',
  'list_documents',
  'list_notes',
  'create_note',
  'update_note',
  'delete_note',
  'list_conversations',
  'read_conversation',
  'create_conversation',
  'reply_conversation',
  'list_tags',
  'create_tag',
  'update_tag',
  'delete_tag',
  'manage_tag_on_application',
  'manage_tag_on_member',
]

export function utilisateur(): Utilisateur {
  const [prenom = '', ...nom] = compte.nom.split(' ')
  return {
    email: `${compte.nom.toLowerCase().replace(' ', '.')}@example.gouv.fr`,
    prenom,
    nom: nom.join(' '),
    authorized_actions: [],
    organismes: [{ uuid: ORGANISME_UUID, nom: db.organisme.nom, authorized_actions: ACTIONS }],
  }
}

// --- Identifiants : l'outil attend des UUID, le proto a des références « OFF-2026-0131 » ---

export function uuidDe(id: string): string {
  const chiffres = id.replace(/\D/g, '').padStart(12, '0').slice(-12)
  return `0ff0e000-0000-4000-8000-${chiffres}`
}

export function offreDe(uuid: string): Offre | undefined {
  return db.offres.find(o => uuidDe(o.id) === uuid)
}

// --- Recrutements ---

function avecCandidatures(o: Offre): boolean {
  return o.modeCandidature === 'ats' && o.etat !== 'brouillon'
}

function iso(date: string): string {
  const jour = /^\d{4}-\d{2}-\d{2}$/.test(date) ? date : dateTri(date)
  return /^\d{4}-\d{2}-\d{2}$/.test(jour) ? `${jour}T09:00:00Z` : new Date().toISOString()
}

function nature(o: Offre): RecrutementsActifs['nature_offre'] {
  return o.ouvertA.includes('Titulaires') && o.ouvertA.some(x => x.startsWith('Contractuel')) ? 'TITULAIRE_CONTRACTUEL' : 'CONTRACTUEL'
}

// Responsables nommés dans les offres du proto, sans être membres de l'organisme : un identifiant par personne.
const horsOrganisme = new Map<string, string>()

/** Le proto désigne un responsable par son nom, ou par son courriel tant que l'invitation est en attente. */
function responsableDe(texte: string): AgentSummary {
  const membre = agentsOrganisme().find(a => `${a.prenom} ${a.nom}` === texte)
  if (membre) {
    return { uuid: membre.uuid, prenom: membre.prenom, nom: membre.nom, email: membre.email, pending: false }
  }
  const uuid = horsOrganisme.get(texte) ?? `a9e0e000-0000-4000-a000-${String(horsOrganisme.size + 1).padStart(12, '0')}`
  horsOrganisme.set(texte, uuid)
  const personne = personneDe(texte)
  return personne.compte
    ? { uuid, prenom: personne.prenom, nom: personne.nom, email: courrielDe(personne.prenom, personne.nom), pending: false }
    : { uuid, prenom: '', nom: '', email: personne.email, pending: true }
}

function commun(o: Offre) {
  return {
    uuid: uuidDe(o.id),
    intitule: o.titre,
    reference_csp: referenceCsp(o),
    unread_conversations: 0,
    responsables: (o.responsables?.length ? o.responsables : [UTILISATEUR]).map(responsableDe),
    authorized_actions: ['get_recrutement'] as RecrutementsActifs['authorized_actions'],
    nature_offre: nature(o),
  }
}

/** En cours : offre en ligne, ou retirée avec des candidatures encore à traiter (même règle que le proto). */
export function recrutementsActifs(): RecrutementsActifs[] {
  return db.offres.filter(o => avecCandidatures(o) && !o.recrutementClos && (o.etat === 'publiee' || o.etat === 'retiree')).map((o) => {
    const liste = candidaturesDe(uuidDe(o.id), o)
    const aTraiter = liste.filter(c => c.etape.categorie === 'ENTREE').length
    const enCours = liste.filter(c => c.etape.categorie === 'EN_COURS').length
    return {
      ...commun(o),
      date_publication: iso(o.dateDebut),
      derniere_activite: iso(o.modifieLe),
      candidatures: { total: liste.length, a_traiter: aTraiter, en_cours: enCours },
    }
  })
}

export function recrutementsArchives(): RecrutementsArchives[] {
  return db.offres.filter(o => avecCandidatures(o) && (o.etat === 'archivee' || o.recrutementClos)).map(o => ({
    ...commun(o),
    date_archivage: o.recrutementClos?.le ?? iso(o.modifieLe),
    finalise: true,
    recrute: null,
    candidatures: { total: candidaturesDe(uuidDe(o.id), o).length },
  }))
}

const CATEGORIES = ['APLUS', 'A', 'B', 'C'] as const

export function recrutementDetail(uuid: string): RecrutementDetail | undefined {
  const o = offreDe(uuid)
  if (!o) {
    return undefined
  }
  const categorie = CATEGORIES.find(c => c === o.categorie.replace('+', 'PLUS')) ?? 'HORS_CATEGORIE'
  return {
    ...RECRUTEMENT_DETAIL,
    uuid,
    intitule: o.titre,
    archive: o.etat === 'archivee' || Boolean(o.recrutementClos),
    date_publication: iso(o.dateDebut),
    localisations: [{ ...RECRUTEMENT_DETAIL.localisations[0], localisation_label: o.lieu || 'Lieu à préciser' }],
    organisme_recruteur: { ...RECRUTEMENT_DETAIL.organisme_recruteur, nom: db.organisme.nom },
    categorie_offre: categorie,
    etapes: ETAPES,
    recrutement_role: 'responsable',
    // Recrutement clos : plus de changement d'étape ; le kanban masque alors lui-même glisser-déposer et sélection.
    authorized_actions: o.recrutementClos ? ACTIONS.filter(a => a !== 'change_etape_candidatures') : ACTIONS,
  }
}

// --- Paramètres de l'organisme (vrais écrans, Alice 01/12/2026) : l'organisme et ses membres viennent du proto ---

type OrganismeDetail = components['schemas']['OrganismeRead']
type AgentOrganisme = components['schemas']['AgentOrganisme']

export function organismeDetail(): OrganismeDetail {
  return {
    uuid: ORGANISME_UUID,
    nom: db.organisme.nom,
    versant: 'FPE',
    siret: '13001860100015',
    superviseurs: db.organisme.superviseur,
    gestion_ats: true,
    date_creation: '2026-09-03',
    date_derniere_activite: new Date().toISOString().slice(0, 10),
    authorized_actions: ['get_organisme', 'update_organisme'],
  } as OrganismeDetail
}

const POSTES = ['Responsable RH', 'Chargé·e de recrutement', 'Gestionnaire RH', 'Chef·fe de service', 'Juriste', 'Chargé·e de mission', 'Assistant·e RH']

// Rôles changés pendant la session (tiroir « Modifier le rôle »), en mémoire.
const rolesModifies = new Map<string, string>()
// Personnes trouvées par courriel, puis rattachées à l'organisme pendant la session.
type AgentRecherche = components['schemas']['AgentRecherche']
const trouves = new Map<string, AgentRecherche>()
const ajoutes: AgentOrganisme[] = []
export function changerRole(agentId: string, role: string): AgentOrganisme | undefined {
  rolesModifies.set(agentId, role)
  return agentsOrganisme().find(a => a.uuid === agentId)
}

/**
 * Membres : le superviseur de l'organisme, puis les agents du proto, avec leurs droits « créer » et « publier » les
 * offres (rôles du proto, `roles.ts`, Alice 02/12/2026).
 */
export function agentsOrganisme(): AgentOrganisme[] {
  const noms = [db.organisme.superviseur, ...db.organisme.agents.map(a => a.nom).filter(n => n !== db.organisme.superviseur)]
  return noms.map((n, i) => {
    const [prenom = '', ...reste] = n.split(' ')
    const nom = reste.join(' ')
    return {
      uuid: `a9e0e000-0000-4000-8000-${String(i + 1).padStart(12, '0')}`,
      organisme_id: ORGANISME_UUID,
      nom,
      prenom,
      email: courrielDe(prenom, nom),
      pending: false,
      poste: POSTES[i % POSTES.length],
      role: rolesModifies.get(`a9e0e000-0000-4000-8000-${String(i + 1).padStart(12, '0')}`)
        ?? (i === 0 ? 'superviseur' : roleDe('agent', db.organisme.agents.find(a => a.nom === n) ?? { creer: false, publier: false })),
      date_derniere_activite: i % 3 === 2 ? null : new Date(Date.now() - i * 86400000).toISOString(),
      date_creation_compte: '2026-09-03T09:00:00Z',
    } as AgentOrganisme
  }).concat(ajoutes.map(a => ({ ...a, role: rolesModifies.get(a.uuid) ?? a.role }) as AgentOrganisme))
}

// Recherche d'un utilisateur par courriel (tiroir « Ajouter un utilisateur », Alice 02/12/2026) : un membre déjà
// rattaché est retrouvé tel quel ; sinon la personne trouvée porte le nom tiré du courriel (prenom.nom@…).

export function rechercherAgent(email: string): AgentRecherche {
  const courriel = email.trim().toLowerCase()
  const membre = agentsOrganisme().find(a => a.email.toLowerCase() === courriel)
  if (membre) {
    return { uuid: membre.uuid, email: membre.email, prenom: membre.prenom, nom: membre.nom, intitule_poste: membre.poste }
  }
  let agent = trouves.get(courriel)
  if (!agent) {
    const [prenom = '', ...reste] = (courriel.split('@')[0] ?? '').split(/[._]+/).filter(Boolean).map(majuscule)
    agent = {
      uuid: `a9e0e000-0000-4000-9000-${String(trouves.size + 1).padStart(12, '0')}`,
      email: courriel,
      prenom,
      nom: reste.join(' '),
      intitule_poste: POSTES[trouves.size % POSTES.length]!,
    }
    trouves.set(courriel, agent)
  }
  return agent
}

/** Rattache la personne trouvée ; `undefined` si elle est déjà membre de l'organisme. */
export function ajouterAgent(agentId: string, role: string): AgentOrganisme | undefined {
  if (agentsOrganisme().some(a => a.uuid === agentId)) {
    return undefined
  }
  const agent = [...trouves.values()].find(a => a.uuid === agentId)
  if (!agent) {
    return undefined
  }
  const membre = {
    uuid: agent.uuid,
    organisme_id: ORGANISME_UUID,
    nom: agent.nom,
    prenom: agent.prenom,
    email: agent.email,
    pending: false,
    poste: agent.intitule_poste,
    role,
    date_derniere_activite: null,
    date_creation_compte: new Date().toISOString(),
  } as AgentOrganisme
  ajoutes.push(membre)
  return membre
}

function majuscule(mot: string): string {
  return mot.split('-').map(m => m.charAt(0).toUpperCase() + m.slice(1)).join('-')
}

function courrielDe(prenom: string, nom: string): string {
  return `${sansAccents(prenom)}.${sansAccents(nom)}@developpement-durable.gouv.fr`.toLowerCase()
}

function sansAccents(t: string): string {
  return t.normalize('NFD').replace(/[\u0300-\u036F]/g, '').replace(/\s+/g, '-')
}
