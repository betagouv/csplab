// Évaluation des candidats d'un recrutement, d'après la « Grille de sélection et d'entretien » du ministère de la Culture
// (2025, transmise par Alice le 08/12/2026) : présélection sur dossier (5 critères notés de 1 à 3, total sur 15), puis
// fiche d'entretien. Données fictives et stables d'une session à l'autre, gardées en mémoire le temps de la session.

import type { components } from '@/types/api'
import { reactive } from 'vue'
import { UTILISATEUR } from '../variants/mvp/store'
import { offreDe } from '../vraie-app/donnees'

type CandidatureListe = components['schemas']['CandidatureListe']

/** 1 : ne satisfait pas, 2 : adéquation moyenne, 3 : conforme aux exigences du poste. */
export type Note = '1' | '2' | '3'
export type Avis = 'favorable' | 'non_favorable'

/** Rappel affiché avec les avis (Alice, 09/12/2026). */
export const MENTION_CONSULTATION = 'Les avis ne sont pas visibles des candidats, mais ils peuvent légalement demander à les consulter.'
export type CritereId = 'competence1' | 'competence2' | 'competence3' | 'experience' | 'formation'

export const CRITERES_IDS: CritereId[] = ['competence1', 'competence2', 'competence3', 'experience', 'formation']

export const BAREME: { value: Note, label: string }[] = [
  { value: '3', label: 'Conforme aux exigences du poste' },
  { value: '2', label: 'Adéquation moyenne aux exigences du poste' },
  { value: '1', label: 'Ne satisfait pas aux exigences du poste' },
]

/** Priorités légales de mutation (onglet « Rappels réglementaires » de la grille, annexe 3). */
export const PRIORITES_MUTATION = [
  'Rapprochement de conjoint ou de partenaire',
  'Situation de handicap',
  'Affectation dans un quartier urbain difficile',
  'Centre des intérêts matériels et moraux en outre-mer',
  'Emploi supprimé (restructuration)',
  'Proche aidant',
  'Rapprochement de la résidence de l\'enfant',
]

export const VECTEURS = ['Choisir le service public', 'LinkedIn', 'Welcome to the Jungle', 'APEC', 'Bouche-à-oreille', 'Autre']

export interface Profil {
  statut: 'titulaire' | 'contractuel'
  categorie: 'A' | 'B' | 'C'
  corps: string
  position: string
  anneesExperience: number
}

export interface Evaluation {
  notes: Partial<Record<CritereId, Note>>
  outils: Avis | null
  /** Priorités légales de mutation : cumulables (Alice, 08/12/2026). */
  prioritesMutation: string[]
  profil: Profil
  /** Présélection : sélectionné pour un entretien à cette date (AAAA-MM-JJ). */
  dateEntretien: string
  entretienConduitPar: string
  motivation: string
  remuneration: string
  vecteur: string
  observations: string
  conclusion: Avis | null
  /** Obligatoire pour un avis défavorable (Alice, 09/12/2026). */
  argumentaire: string
  modifieePar: string | null
}

/**
 * Classement à deux rangs (Alice, 08/12/2026). Le rang des notes (calculé sur le total) reste visible ; le rang final
 * est l'ordre envoyé, où l'équipe peut remonter un candidat (priorité légale de mutation…) avec un motif.
 *
 * Circuit de validation (Alice, 08/12/2026) : l'équipe de recrutement, qui remplit la grille, valide son classement et
 * l'envoie pour vérification aux personnes qui valident (en lecture sur la grille). Elles valident (le recrutement est
 * terminé) ou demandent un changement d'ordre : le classement revient alors à l'équipe, avec leur commentaire.
 */
export type EtatClassement = 'en_verification' | 'valide' | 'a_revoir'

export interface PassageCircuit {
  qui: string
  le: string
  action: 'envoye' | 'valide' | 'a_revoir'
  commentaire?: string
}

export interface Classement {
  /** Personne qui a envoyé le classement. */
  par: string
  le: string
  etat: EtatClassement
  /** Candidatures évaluées, dans l'ordre envoyé. */
  ordre: string[]
  /** Motif, pour chaque candidature remontée au-dessus de sa place selon les notes. */
  motifs: Record<string, string>
  historique: PassageCircuit[]
}

/** Personnes identifiées pour valider le classement (démo). */
export const VALIDEURS = ['Isabelle Fournier']

export const MOTIFS_REMONTEE = ['Priorité légale de mutation', 'Résultat de l\'entretien', 'Autre']

// --- Critères d'un recrutement : les 3 compétences viennent de l'offre, puis expérience et formation ---

export function criteres(recrutementUuid: string): Record<CritereId, string> {
  const competences = offreDe(recrutementUuid)?.competences ?? []
  return {
    competence1: competences[0] ?? 'Compétence 1',
    competence2: competences[1] ?? 'Compétence 2',
    competence3: competences[2] ?? 'Compétence 3',
    experience: 'Expérience professionnelle en rapport avec le poste',
    formation: 'Formation en rapport avec le poste',
  }
}

export const CRITERES_COURTS: Record<Exclude<CritereId, `competence${number}`>, string> = {
  experience: 'Expérience',
  formation: 'Formation',
}

// --- Génération déterministe ---

const CORPS = ['Secrétaire administratif', 'Adjoint administratif', 'Attaché d\'administration']
const POSITIONS = [
  'DDFiP de l\'Hérault — service paie',
  'Rectorat de Montpellier — DRH',
  'Mairie de Nîmes — pôle RH',
  'CHU de Toulouse — bureau de la paie',
  'Préfecture du Gard — SGCD',
  'Cabinet comptable privé',
  'DREAL Occitanie — SG',
  'Région Occitanie — DRH',
]

/** Notes de démonstration, par rang du candidat : de bons profils et des profils moyens. */
const MODELES: Note[][] = [
  ['3', '3', '2', '3', '2'],
  ['2', '2', '2', '1', '2'],
  ['3', '2', '3', '3', '3'],
  ['1', '2', '1', '2', '1'],
  ['2', '3', '2', '2', '3'],
  ['3', '3', '3', '2', '2'],
  ['2', '1', '2', '2', '2'],
  ['2', '2', '3', '3', '1'],
]

/** Candidat retenu : 14 / 15, au-dessus du meilleur des autres (13). */
const RETENU: Note[] = ['3', '3', '3', '3', '2']

const OBSERVATIONS = [
  'Bonne compréhension du poste. Expérience confirmée de la paie des contractuels.',
  'Profil débutant, motivé. À revoir sur les éléments variables de paie.',
  'Très à l\'aise sur RIFSEEP. Disponible au 1er février.',
]

const evaluations = reactive(new Map<string, Evaluation>())
const classements = reactive(new Map<string, Classement>())
// Ordre ajusté à la main dans la grille, avant envoi (Alice, 09/12/2026).
const brouillons = reactive(new Map<string, string[]>())

function rang(c: CandidatureListe): number {
  return Number(c.uuid.slice(-4))
}

function jourDecale(jours: number): string {
  const d = new Date()
  d.setDate(d.getDate() + jours)
  return d.toISOString().slice(0, 10)
}

function generer(c: CandidatureListe): Evaluation {
  const i = rang(c)
  const categorie = c.etape.categorie
  // Les nouvelles candidatures (catégorie de la 1re étape) ne sont pas encore évaluées.
  const evaluee = categorie !== 'ENTREE' && i !== 7
  // Le candidat retenu (étape Recrutement) est en tête du classement, seul (retour Alice, 08/12/2026).
  const modele = categorie === 'ACCEPTE' ? RETENU : MODELES[i % MODELES.length]!
  const notes: Evaluation['notes'] = {}
  if (evaluee) {
    CRITERES_IDS.forEach((id, k) => {
      notes[id] = modele[k]
    })
  }
  const passeEntretien = categorie === 'EN_COURS' || categorie === 'ACCEPTE'
  const entretienFait = categorie === 'ACCEPTE' || (passeEntretien && i % 2 === 0)
  const titulaire = i % 3 !== 1
  return {
    notes,
    outils: categorie === 'ACCEPTE' || (evaluee && i % 4 === 0) ? 'favorable' : evaluee && i % 7 === 3 ? 'non_favorable' : null,
    // Démo : Léa (i = 4) cumule deux priorités, Chloé (i = 2) en a une.
    prioritesMutation: i === 4 ? [PRIORITES_MUTATION[0]!, PRIORITES_MUTATION[5]!] : i === 2 ? [PRIORITES_MUTATION[1]!] : [],
    profil: {
      statut: titulaire ? 'titulaire' : 'contractuel',
      categorie: i % 5 === 0 ? 'A' : i % 5 === 3 ? 'C' : 'B',
      corps: titulaire ? CORPS[i % CORPS.length]! : '',
      position: POSITIONS[i % POSITIONS.length]!,
      anneesExperience: 1 + ((i * 5) % 14),
    },
    dateEntretien: passeEntretien ? jourDecale(entretienFait ? -(2 + (i % 5)) : 2 + (i % 6)) : '',
    entretienConduitPar: passeEntretien ? UTILISATEUR : '',
    motivation: entretienFait ? 'Souhaite rejoindre un service RH de l\'État, intéressée par la paie des contractuels.' : '',
    remuneration: entretienFait ? `${28 + (i % 6)} 000 € brut annuel` : '',
    vecteur: entretienFait ? VECTEURS[i % 3]! : '',
    observations: entretienFait ? OBSERVATIONS[i % OBSERVATIONS.length]! : '',
    // Refusé : avis non favorable, mais il garde son rang (Alice, 08/12/2026 : l'ordre du manager peut être revu
    // ensuite au regard des priorités légales, il reste utile de le garder).
    conclusion: categorie === 'REFUS' ? 'non_favorable' : categorie === 'ACCEPTE' ? 'favorable' : entretienFait ? (i % 4 === 2 ? 'non_favorable' : 'favorable') : null,
    argumentaire: '',
    modifieePar: evaluee ? (i % 2 ? 'Julien Lefèvre' : UTILISATEUR) : null,
  }
}

export function evaluationDe(c: CandidatureListe): Evaluation {
  let e = evaluations.get(c.uuid)
  if (!e) {
    e = generer(c)
    if (e.conclusion === 'non_favorable') {
      e.argumentaire = 'Maîtrise insuffisante des éléments variables de paie au regard des exigences du poste.'
    }
    evaluations.set(c.uuid, e)
  }
  return e
}

/** Pour le panneau d'une candidature, qui n'a que l'identifiant : l'évaluation a déjà été créée par la liste. */
export function evaluationParUuid(uuid: string): Evaluation | undefined {
  return evaluations.get(uuid)
}

/** Candidature passée à l'étape Refus (kanban, panneau) : son avis devient non favorable ; son rang ne change pas. */
export function marquerRefusee(uuid: string): void {
  const e = evaluations.get(uuid)
  if (e) {
    e.conclusion = 'non_favorable'
  }
}

/**
 * Candidature passée à l'étape Entretien : la date de sélection pour l'entretien est remplie (aujourd'hui) si elle
 * était vide. Alice, 08/12/2026 : la date vient du changement d'étape, elle n'est plus demandée dans la fiche.
 */
export function marquerEntretien(uuid: string): void {
  const e = evaluations.get(uuid)
  if (e && !e.dateEntretien) {
    e.dateEntretien = new Date().toISOString().slice(0, 10)
  }
}

// --- Calculs ---

/** Total sur 15, ou null tant que les 5 critères ne sont pas tous notés. */
export function total(e: Evaluation): number | null {
  const notes = CRITERES_IDS.map(id => e.notes[id])
  if (notes.some(n => !n)) {
    return null
  }
  return notes.reduce((s, n) => s + Number(n), 0)
}

export function nbNotes(e: Evaluation): number {
  return CRITERES_IDS.filter(id => e.notes[id]).length
}

/** Couleurs de la grille : 5-8 orange, 9-11 jaune, 12-15 vert. */
export function niveau(t: number | null): 'faible' | 'moyen' | 'bon' | null {
  if (t === null) {
    return null
  }
  return t >= 12 ? 'bon' : t >= 9 ? 'moyen' : 'faible'
}

// --- Classement : rang sur le total, ex aequo au même rang, calculé sur tout le recrutement ---

export interface Place {
  rang: number | null
  total: number | null
  exAequo: boolean
}

export function placesDe(liste: CandidatureListe[]): Map<string, Place> {
  const totaux = new Map(liste.map(c => [c.uuid, total(evaluationDe(c))]))
  const tries = [...totaux.values()].filter((t): t is number => t !== null).sort((a, b) => b - a)
  return new Map([...totaux].map(([uuid, t]) => [uuid, {
    rang: t === null ? null : tries.indexOf(t) + 1,
    total: t,
    exAequo: t !== null && tries.filter(x => x === t).length > 1,
  }]))
}

export function nombreEvalues(liste: CandidatureListe[]): number {
  return liste.filter(c => total(evaluationDe(c)) !== null).length
}

/** « 1er », « 2e »… */
export function ordinal(rang: number): string {
  return rang === 1 ? '1er' : `${rang}e`
}

// --- Validation du classement, par recrutement ---

export function classementDe(recrutementUuid: string): Classement | undefined {
  return classements.get(recrutementUuid)
}

/** Ordre selon les notes : candidatures évaluées, total décroissant ; ex aequo dans l'ordre de la liste. */
export function ordreNotes(liste: CandidatureListe[]): CandidatureListe[] {
  return liste
    .map((c, i) => ({ c, i, t: total(evaluationDe(c)) }))
    .filter(x => x.t !== null)
    .sort((a, b) => b.t! - a.t! || a.i - b.i)
    .map(x => x.c)
}

/**
 * Rang proposé par l'équipe avant envoi (Alice, 09/12/2026) : l'ordre ajusté à la main dans la grille, sinon l'ordre
 * déjà envoyé si un changement a été demandé, sinon l'ordre des notes. Les candidatures nouvellement évaluées vont à
 * la fin ; celles qui ne sont plus évaluées sortent.
 */
export function ordrePropose(recrutementUuid: string, liste: CandidatureListe[]): string[] {
  const notes = ordreNotes(liste).map(c => c.uuid)
  const c = classements.get(recrutementUuid)
  const base = brouillons.get(recrutementUuid) ?? (c?.etat === 'a_revoir' ? c.ordre : null)
  if (!base) {
    return notes
  }
  return [...base.filter(u => notes.includes(u)), ...notes.filter(u => !base.includes(u))]
}

/** Monte (delta -1) ou descend (delta +1) une candidature dans le rang proposé. */
export function deplacerRang(recrutementUuid: string, liste: CandidatureListe[], uuid: string, delta: -1 | 1): void {
  const ordre = ordrePropose(recrutementUuid, liste)
  const i = ordre.indexOf(uuid)
  const j = i + delta
  if (i < 0 || j < 0 || j >= ordre.length) {
    return
  }
  ;[ordre[i], ordre[j]] = [ordre[j]!, ordre[i]!]
  brouillons.set(recrutementUuid, ordre)
}

/** L'équipe valide son classement et l'envoie pour vérification. */
export function envoyerClassement(recrutementUuid: string, ordre: string[], motifs: Record<string, string>): void {
  const le = new Date().toISOString()
  const historique = [...(classements.get(recrutementUuid)?.historique ?? []), { qui: UTILISATEUR, le, action: 'envoye' as const }]
  classements.set(recrutementUuid, { par: UTILISATEUR, le, etat: 'en_verification', ordre, motifs, historique })
  brouillons.delete(recrutementUuid)
}

/** Réponse de la personne qui valide : classement validé, ou changement d'ordre demandé (avec commentaire). */
export function repondreClassement(recrutementUuid: string, decision: 'valide' | 'a_revoir', commentaire?: string): void {
  const c = classements.get(recrutementUuid)
  if (!c) {
    return
  }
  c.etat = decision
  c.historique.push({ qui: VALIDEURS[0]!, le: new Date().toISOString(), action: decision, commentaire })
}

/** Dernière réponse de la personne qui valide. */
export function derniereReponse(c: Classement | undefined): PassageCircuit | undefined {
  return [...(c?.historique ?? [])].reverse().find(p => p.action !== 'envoye')
}

/** Rang dans l'ordre envoyé (proposé ou validé), ou null. */
export function rangFinal(recrutementUuid: string, uuid: string): number | null {
  const ordre = classements.get(recrutementUuid)?.ordre ?? []
  const i = ordre.indexOf(uuid)
  return i < 0 ? null : i + 1
}

/**
 * Démo du circuit : Léa Nicolas, prioritaire, remontée de la 4e à la 2e place, envoyé par l'équipe. Selon l'étape :
 * en vérification, validé, ou changement d'ordre demandé.
 */
export function classementDemo(recrutementUuid: string, suffixe: string, etat: EtatClassement = 'valide'): void {
  const uuid = (n: number) => `ca0d0000-0000-4000-8000-${suffixe}${String(n).padStart(4, '0')}`
  const hier = new Date(Date.now() - 86_400_000).toISOString()
  const maintenant = new Date().toISOString()
  const historique: PassageCircuit[] = [{ qui: UTILISATEUR, le: hier, action: 'envoye' }]
  if (etat === 'valide') {
    historique.push({ qui: VALIDEURS[0]!, le: maintenant, action: 'valide' })
  }
  if (etat === 'a_revoir') {
    historique.push({
      qui: VALIDEURS[0]!,
      le: maintenant,
      action: 'a_revoir',
      commentaire: 'Chloé Dumas bénéficie d\'une priorité légale (situation de handicap) : merci de la recevoir en entretien et de la reclasser avant validation.',
    })
  }
  brouillons.delete(recrutementUuid)
  classements.set(recrutementUuid, {
    par: UTILISATEUR,
    le: hier,
    etat,
    ordre: [9, 4, 5, 8, 6].map(uuid),
    motifs: { [uuid(4)]: 'Priorité légale de mutation' },
    historique,
  })
}

export function rouvrirClassement(recrutementUuid: string): void {
  classements.delete(recrutementUuid)
  brouillons.delete(recrutementUuid)
}
