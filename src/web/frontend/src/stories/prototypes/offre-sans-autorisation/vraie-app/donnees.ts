// Données que le « faux serveur » sert aux vrais écrans de l'application : les recrutements viennent des offres
// du proto (une offre publiée avec candidatures dans l'outil devient un recrutement). Le reste (candidatures,
// étapes, équipe, étiquettes, messages) vient des données fictives des tests de l'application (`src/test/fixtures`).

import type { Offre } from '../variants/mvp/store'
import type { Utilisateur } from '@/api/utilisateur'
import type { components } from '@/types/api'
import { CANDIDATURE_LISTE, RECRUTEMENT_DETAIL } from '@/test/fixtures/candidatures'
import { dateTri, db, UTILISATEUR } from '../variants/mvp/store'
import { referenceCsp } from '../variants/mvp/suivi'
import { candidaturesDe } from './candidatures'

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
  const [prenom = '', ...nom] = UTILISATEUR.split(' ')
  return {
    email: 'camille.moreau@example.gouv.fr',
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

function commun(o: Offre) {
  return {
    uuid: uuidDe(o.id),
    intitule: o.titre,
    reference_csp: referenceCsp(o),
    unread_conversations: 0,
    responsables: (o.responsables?.length ? o.responsables : [UTILISATEUR]).map(nom => ({ nom })),
    authorized_actions: ['get_recrutement'] as RecrutementsActifs['authorized_actions'],
    nature_offre: nature(o),
  }
}

/** En cours : offre en ligne, ou retirée avec des candidatures encore à traiter (même règle que le proto). */
export function recrutementsActifs(): RecrutementsActifs[] {
  return db.offres.filter(o => avecCandidatures(o) && (o.etat === 'publiee' || o.etat === 'retiree')).map((o) => {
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
  return db.offres.filter(o => avecCandidatures(o) && o.etat === 'archivee').map(o => ({
    ...commun(o),
    date_archivage: iso(o.modifieLe),
    finalise: true,
    recrute: null,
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
    archive: o.etat === 'archivee',
    date_publication: iso(o.dateDebut),
    localisations: [{ ...RECRUTEMENT_DETAIL.localisations[0], localisation_label: o.lieu || 'Lieu à préciser' }],
    organisme_recruteur: { ...RECRUTEMENT_DETAIL.organisme_recruteur, nom: db.organisme.nom },
    categorie_offre: categorie,
    etapes: CANDIDATURE_LISTE.etapes,
    recrutement_role: 'responsable',
    authorized_actions: ACTIONS,
  }
}
