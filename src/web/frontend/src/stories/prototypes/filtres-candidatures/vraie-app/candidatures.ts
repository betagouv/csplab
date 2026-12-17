// Candidatures fictives d'un recrutement du proto, servies aux vrais écrans (kanban, liste, panneau d'une candidature).
// Leur nombre suit celui du proto (`candidatures()` : total et nouvelles) ; noms et dates sont stables d'une session à
// l'autre. Les changements d'étape faits dans le kanban sont gardés jusqu'à la prochaine ouverture du prototype.

import type { Offre } from '../variants/mvp/store'
import type { components } from '@/types/api'
import { CANDIDATURE_LISTE } from '@/test/fixtures/candidatures'
import { candidatures as compte } from '../variants/mvp/recrutement'

type CandidatureListe = components['schemas']['CandidatureListe']
type Etiquette = components['schemas']['TagDetail']
type CandidatureDetail = components['schemas']['CandidatureDetail']

// Étape « Recrutement » (catégorie ACCEPTE) ajoutée aux étapes de test (Alice, 04/12/2026) : la clôture d'un recrutement
// dépend de la présence d'un candidat retenu (ticket 2455).
const RECRUTEMENT = { uuid: 'dddddddd-0001-0001-0001-0000000000a4', nom: 'Recrutement', categorie: 'ACCEPTE' as const, motif_refus_required: false }
export const ETAPES = [...CANDIDATURE_LISTE.etapes, RECRUTEMENT]
const [RECEPTION, ENTRETIEN, REFUS] = ETAPES
/** Candidats retenus (étape « Recrutement ») dans les recrutements de démonstration. */
const RETENUS: Record<string, number> = { 'OFF-2026-0131': 1 }

/** Étiquettes de l'organisme pour les candidatures (ticket betagouv/csplab#2824). */
export const ETIQUETTES: Etiquette[] = ([
  ['À rappeler', 'orange'],
  ['Profil senior', 'vert'],
  ['Profil junior', 'menthe'],
  ['Mobilité interne', 'bleu'],
  ['Contractuel', 'violet'],
  ['Disponible tout de suite', 'jaune'],
  ['Dossier incomplet', 'rouge'],
  ['Vivier', 'beige'],
  ['Expérience en paie', 'rose'],
  ['Logiciel RenoiRH', 'gris'],
  ['Références vérifiées', 'vert'],
  ['Prétentions à discuter', 'orange'],
  ['Reconversion', 'menthe'],
  ['Temps partiel souhaité', 'violet'],
  ['Déjà reçu en entretien', 'bleu'],
  ['Recommandé par un agent', 'jaune'],
] as const).map(([name, color], i) => ({ uuid: `aaaaaaaa-0002-4001-8001-${String(i + 1).padStart(12, '0')}`, name, color, category: 'candidature' as const, usage_count: 0 }))

/** Une candidature sur trois sans étiquette, les autres avec une ou deux. */
function etiquettesDe(i: number): Etiquette[] {
  return i % 3 === 2 ? [] : [...new Set(i % 3 === 0 ? [i % 16] : [i % 16, (i * 3 + 1) % 16])].map(n => ETIQUETTES[n]!)
}

const PRENOMS = ['Inès', 'Thomas', 'Clara', 'Mehdi', 'Julie', 'Antoine', 'Sarah', 'Lucas', 'Emma', 'Yanis', 'Chloé', 'Hugo', 'Léa', 'Karim', 'Manon', 'Nathan', 'Zoé', 'Bastien', 'Aïcha', 'Romain']
const NOMS = ['Garnier', 'Rousseau', 'Faure', 'Benali', 'Mercier', 'Lambert', 'Girard', 'Bonnet', 'Fontaine', 'Chevalier', 'Robin', 'Masson', 'Nicolas', 'Henry', 'Roux', 'Perrin', 'Morel', 'Gauthier', 'Dumas', 'Blanc']

const parRecrutement = new Map<string, { o: Offre, liste: CandidatureListe[] }>()

function ilYaJours(jours: number, heure: number): string {
  const d = new Date()
  d.setHours(heure, 0, 0, 0)
  d.setDate(d.getDate() - jours)
  return d.toISOString()
}

function generer(o: Offre, recrutementUuid: string): CandidatureListe[] {
  const { total, nouvelles } = compte(o)
  const graine = [...o.id].reduce((s, c) => s + c.charCodeAt(0), 0)
  const suffixe = recrutementUuid.slice(-8)
  return Array.from({ length: total }, (_, i) => {
    // Les nouvelles sont les plus récentes ; parmi les autres, deux tiers en entretien, un tiers refusées.
    const etape = i < nouvelles ? RECEPTION : i >= total - (RETENUS[o.id] ?? 0) ? RECRUTEMENT : (i - nouvelles) % 3 === 2 ? REFUS : ENTRETIEN
    const jours = Math.floor(i * 1.5)
    return {
      uuid: `ca0d0000-0000-4000-8000-${suffixe}${String(i).padStart(4, '0')}`,
      date_soumission: ilYaJours(jours, 9 + (i % 8)),
      date_derniere_activite: ilYaJours(Math.max(0, jours - 1), 10 + (i % 7)),
      unread_conversations: i % 7 === 1 ? 1 + (i % 2) : 0,
      tags: etiquettesDe(i),
      candidat: {
        uuid: `ca0da000-0000-4000-8000-${suffixe}${String(i).padStart(4, '0')}`,
        prenom: PRENOMS[(graine + i) % PRENOMS.length],
        nom: NOMS[(graine * 3 + i * 7) % NOMS.length],
      },
      etape: { uuid: etape.uuid, nom: etape.nom, categorie: etape.categorie },
    }
  })
}

/** Remet les candidatures à leur étape de départ. */
export function oublierCandidatures(): void {
  parRecrutement.clear()
}

export function candidaturesDe(recrutementUuid: string, o: Offre): CandidatureListe[] {
  let r = parRecrutement.get(recrutementUuid)
  if (!r) {
    r = { o, liste: generer(o, recrutementUuid) }
    parRecrutement.set(recrutementUuid, r)
  }
  return r.liste
}

function trouver(candidatureUuid: string): { o: Offre, liste: CandidatureListe[], c: CandidatureListe } | undefined {
  for (const { o, liste } of parRecrutement.values()) {
    const c = liste.find(x => x.uuid === candidatureUuid)
    if (c) {
      return { o, liste, c }
    }
  }
  return undefined
}

const ACCENTS: Record<string, string> = { é: 'e', è: 'e', ï: 'i', î: 'i', ç: 'c', à: 'a' }

function sansAccents(texte: string): string {
  return [...texte].map(c => ACCENTS[c] ?? c).join('')
}

export function detailCandidature(candidatureUuid: string): CandidatureDetail | undefined {
  const t = trouver(candidatureUuid)
  if (!t) {
    return undefined
  }
  const { o, liste, c } = t
  return {
    uuid: c.uuid,
    candidat: { ...c.candidat, email: `${sansAccents(c.candidat.prenom)}.${sansAccents(c.candidat.nom)}@example.fr`.toLowerCase() },
    recrutement_intitule: o.titre,
    etapes: ETAPES.map(({ uuid, nom }) => ({ uuid, nom })),
    etape_actuelle: { uuid: c.etape.uuid, nom: c.etape.nom },
    motif_refus: null,
    date_candidature: c.date_soumission,
    date_derniere_maj_candidat: null,
    date_derniere_maj_recruteur: null,
    document_uuid: null,
    navigation_candidature_uuids: liste.filter(x => x.etape.uuid === c.etape.uuid).map(x => x.uuid),
    tags: c.tags,
    // Recrutement clos : plus de changement d'étape (ticket 2455).
    authorized_actions: o.recrutementClos ? [] : ['change_etape_candidatures', 'update_motif_refus'],
  }
}

export function changerEtiquette(candidatureUuid: string, etiquetteUuid: string, ajout: boolean): void {
  const c = trouver(candidatureUuid)?.c
  const e = ETIQUETTES.find(x => x.uuid === etiquetteUuid)
  if (c && e) {
    Object.assign(c, { tags: ajout ? [...c.tags, e] : c.tags.filter(t => t.uuid !== e.uuid) })
  }
}

export function changerEtape(etapeUuid: string, candidatureUuids: string[]): string[] {
  const etape = ETAPES.find(e => e.uuid === etapeUuid)
  if (!etape) {
    return []
  }
  return candidatureUuids.filter((uuid) => {
    const t = trouver(uuid)
    if (t) {
      t.c.etape = { uuid: etape.uuid, nom: etape.nom, categorie: etape.categorie }
    }
    return Boolean(t)
  })
}
