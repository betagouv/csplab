// Statut unique et « action à faire » pour la liste des offres, du point de vue de la personne
// qui suit l'offre (pas du valideur). Le statut réunit état de publication et état de la validation.

import type { Ecran } from './nav'
import type { Offre } from './store'
import { champsObligatoires, champsSocle, manquesAnnonce } from './aide'
import { etapesDe } from './etapes'
import { aujourdhui, aValiderParMoi, dateLongue, dateTri, db, joursRestants, le, peutCreer, termineBientot, validationManquante } from './store'

/** Le socle est rempli : on peut demander l'autorisation (doc PO, section 4). */
export function socleComplet(o: Offre): boolean {
  return champsSocle(o).every(c => c.ok)
}

/** Publier passe toujours par l'étape « Aperçu et publication » du formulaire (Alice, 10/12/2026). */
export function ecranApercu(o: Offre): Ecran {
  return { nom: 'rediger', id: o.id, etape: etapesDe(o).length + 1 }
}

/**
 * Proposition « une vue par état » (Alice, 30/12/2026) : tant que l'offre n'est qu'entre les mains du rédacteur
 * (en préparation, demande d'autorisation pas encore envoyée), elle s'ouvre toujours dans le formulaire à étapes.
 * Une fois engagée (demande envoyée, correction demandée, autorisée, refusée, publiée), dans la vue de l'offre.
 */
export function enFormulaire(o: Offre): boolean {
  return o.etat === 'brouillon' && (!db.organisme.validationActive || (o.validationEtat === 'non_demandee' && !o.correction))
}

/** Première partie de l'annonce où il reste un champ obligatoire à remplir. */
function partieACompleter(o: Offre): string | undefined {
  return champsObligatoires(o).find(c => !c.ok)?.partie
}

/**
 * Aiguille vers la bonne vue de l'offre. Formulaire : sur l'étape demandée, sinon la première incomplète, sinon
 * « Aperçu et publication ». Vue de l'offre : sur le bloc demandé ou le premier à compléter, ouvert en modification.
 * L'étape « Aperçu et publication » reste le passage pour publier, quelle que soit la vue.
 */
export function aiguiller(e: Ecran): Ecran {
  if (e.nom !== 'offre' && e.nom !== 'rediger') {
    return e
  }
  const o = db.offres.find(x => x.id === e.id)
  if (!o || o.etat !== 'brouillon') {
    return e
  }
  const etapes = etapesDe(o)
  if (e.nom === 'offre' && enFormulaire(o)) {
    const demandee = etapes.findIndex(x => x.id === e.section)
    const manque = etapes.findIndex(x => x.id === partieACompleter(o))
    const etape = demandee >= 0 ? demandee : manque
    return { nom: 'rediger', id: o.id, etape: etape >= 0 ? etape + 1 : etapes.length + 1, demande: e.section === 'demander' || undefined }
  }
  if (e.nom === 'rediger' && !enFormulaire(o) && !(e.etape && e.etape > etapes.length)) {
    return { nom: 'offre', id: o.id, section: (e.etape ? etapes[e.etape - 1]?.id : undefined) ?? partieACompleter(o) }
  }
  return e
}

export type StatutListe = 'brouillon' | 'validation_attente' | 'validation_refusee' | 'validee' | 'prete' | 'publiee' | 'retiree' | 'archivee'

export const STATUTS: Record<StatutListe, { label: string, type: 'info' | 'new' | 'warning' | 'error' | 'success', contour?: boolean }> = {
  brouillon: { label: 'En préparation', type: 'info' },
  validation_attente: { label: 'Validation en attente', type: 'warning' },
  validation_refusee: { label: 'Validation refusée', type: 'error' },
  // « Validée » : la validation peut être demandée à tout moment, une offre validée n'est donc pas forcément complète.
  validee: { label: 'Validée', type: 'success' },
  // Organisme sans circuit de validation : annonce complète, il ne reste qu'à publier.
  prete: { label: 'Prête à publier', type: 'new' },
  publiee: { label: 'En ligne', type: 'success' },
  retiree: { label: 'Retirée', type: 'warning', contour: true },
  archivee: { label: 'Archivée', type: 'info', contour: true },
}

export function statutListe(o: Offre): StatutListe {
  if (o.etat !== 'brouillon') {
    return o.etat
  }
  if (o.validationEtat === 'en_attente') {
    return 'validation_attente'
  }
  if (o.validationEtat === 'refusee') {
    return 'validation_refusee'
  }
  if (o.validationEtat === 'validee') {
    return 'validee'
  }
  return !validationManquante(o) && !manquesAnnonce(o).length ? 'prete' : 'brouillon'
}

export interface ActionAFaire {
  label: string
  /** Précision affichée sous le lien. */
  detail?: string
  /** Absent : simple information, sans lien. */
  ecran?: Ecran
}

export function actionAFaire(o: Offre): ActionAFaire | null {
  const offre = { nom: 'offre' as const, id: o.id }
  if (db.organisme.validationActive && aValiderParMoi(o)) {
    return { label: 'Vérifier', ecran: offre }
  }
  switch (statutListe(o)) {
    case 'brouillon':
      // Annonce en cours de rédaction : pas d'action à mettre en avant, le statut suffit.
      return null
    case 'validation_attente':
      // Rien à faire pour le demandeur : le statut suffit, le détail des réponses est sur la page de l'offre.
      return null
    case 'validation_refusee':
      return { label: 'Corriger l\'offre', ecran: offre }
    case 'validee':
      return manquesAnnonce(o).length ? { label: 'Compléter l\'offre', ecran: offre } : { label: db.organisme.validationActive ? 'Publier' : 'Vérifier et publier', ecran: ecranApercu(o) }
    case 'prete':
      return { label: db.organisme.validationActive ? 'Publier' : 'Vérifier et publier', ecran: ecranApercu(o) }
    case 'publiee': {
      if (termineBientot(o)) {
        const j = joursRestants(o.dateFin)
        return { label: `Prolonger (fin ${j <= 0 ? 'aujourd\'hui' : `dans ${j} j`})`, ecran: offre }
      }
      // Publication en cours sans échéance proche : rien à faire.
      return null
    }
    case 'retiree':
      return { label: 'Remettre en ligne', ecran: { ...offre, section: 'remettre' } }
    default:
      return null
  }
}

/** « 12 nov. 2026 » */
export function dateCourte(date: string): string {
  return date ? new Date(`${date}T12:00:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' }) : '-'
}

/** La référence Choisir le Service Public n'existe qu'une fois l'offre publiée. */
export function referenceCsp(o: Offre): string {
  return o.etat === 'brouillon' ? '-' : `CSP-${o.id.slice(4).replace('-', '')}`
}

// --- Tableau « Mes offres d'emploi » (sans autorisation) : onglets par statut (Alice, 25/11/2026) ---

export type CategorieOffre = 'brouillon' | 'en_ligne' | 'hors_ligne' | 'archivee'

/**
 * Catégories (et onglets) des offres. « Hors ligne » (Alice, 03/12/2026) remplace l'onglet « En pause » : il réunit les
 * offres mises en pause et celles dont la publication est terminée (date de fin atteinte), voir `statutHorsLigne`.
 */
export const CATEGORIES_OFFRE: { id: CategorieOffre, label: string, badge: 'info' | 'new' | 'warning' | 'error' | 'success' }[] = [
  { id: 'brouillon', label: 'En préparation', badge: 'new' },
  { id: 'en_ligne', label: 'En ligne', badge: 'success' },
  { id: 'hors_ligne', label: 'Hors ligne', badge: 'warning' },
  { id: 'archivee', label: 'Archivée', badge: 'info' },
]

/** Onglets de la liste : un par statut, puis « Toutes ». Pas de « À valider » : organisme sans autorisation. */
export const PHASES: { id: CategorieOffre, label: string }[] = CATEGORIES_OFFRE.map(c => ({ id: c.id, label: c.label }))

export function televersee(o: Offre): boolean {
  return o.origineContenu === 'televersement'
}

/**
 * Offre téléversée d'un organisme qui n'utilise pas l'ATS (diffusion, ticket #2931, 30/12/2026) : en lecture seule,
 * sans aucune action. Celle d'un organisme qui utilise l'ATS (ingestion) se gère comme les autres.
 */
export function verrouillee(o: Offre): boolean {
  return televersee(o) && db.organisme.utiliseAts === false
}

export function horsAts(o: Offre): boolean {
  return o.modeCandidature !== 'ats'
}

export function categorieOffre(o: Offre): CategorieOffre {
  return o.etat === 'publiee' ? 'en_ligne' : o.etat === 'retiree' ? 'hors_ligne' : o.etat === 'archivee' ? 'archivee' : 'brouillon'
}

/** « 15 octobre 2026 », « Aujourd'hui, 11:27 », « Hier » ou « 2026-10-15 » → nombre de jours écoulés. */
function joursDepuis(date: string | undefined): number | null {
  if (!date) {
    return null
  }
  if (date.startsWith('Aujourd')) {
    return 0
  }
  if (date.startsWith('Hier')) {
    return 1
  }
  const iso = /^\d{4}-\d{2}-\d{2}$/.test(date) ? date : dateTri(date)
  return /^\d{4}-\d{2}-\d{2}$/.test(iso) ? Math.max(0, -joursRestants(iso)) : null
}

/** Temps passé dans le statut : « depuis 6 jours ». */
export function depuis(o: Offre): string {
  const date = { brouillon: o.creeLe, en_ligne: o.dateDebut, hors_ligne: o.dateFin && o.dateFin < aujourdhui() ? o.dateFin : o.retireeLe, archivee: o.archiveeLe }[categorieOffre(o)]
  const j = joursDepuis(date)
  if (j === null) {
    return ''
  }
  return j === 0 ? 'depuis aujourd\'hui' : `depuis ${j} jour${j > 1 ? 's' : ''}`
}

/** Prochaine étape : un lien quand il y a quelque chose à faire, sinon un texte. Jamais vide. */
export function prochaineEtape(o: Offre, peutPublier = true): ActionAFaire {
  const offre = { nom: 'offre' as const, id: o.id }
  switch (categorieOffre(o)) {
    case 'brouillon':
      // Circuit d'autorisation (Alice, 11/12/2026) : la demande d'abord, puis la publication.
      if (db.organisme.validationActive && o.validationEtat === 'en_attente') {
        return aValiderParMoi(o)
          ? { label: 'Vérifier', ecran: offre }
          : { label: 'En attente d\'autorisation', detail: `${(o.validations ?? []).filter(v => v.decision === 'accord').length} / ${(o.validations ?? []).length} autorisations` }
      }
      if (o.validationEtat === 'refusee') {
        return { label: 'Recrutement refusé' }
      }
      if (o.validationEtat === 'non_demandee') {
        if (o.correction) {
          return { label: 'Corriger la demande', detail: o.correction.nom, ecran: { nom: 'rediger', id: o.id } }
        }
        const socle = champsSocle(o)
        return socleComplet(o)
          ? { label: 'Demander l\'autorisation', ecran: { ...offre, section: 'demander' } }
          : { label: 'Compléter la demande', detail: `${socle.filter(c => c.ok).length} / ${socle.length} champs pour l'autorisation`, ecran: { nom: 'rediger', id: o.id } }
      }
      if (manquesAnnonce(o).length) {
        // Retour PO (L11) : dire où on en est, pas seulement qu'il reste à faire.
        const champs = champsObligatoires(o)
        return { label: 'Compléter l\'annonce', detail: `${champs.filter(c => c.ok).length} / ${champs.length} champs obligatoires`, ecran: { nom: 'rediger', id: o.id } }
      }
      return peutPublier ? { label: 'Publier', ecran: { nom: 'publier', id: o.id } } : { label: 'À publier par un agent habilité' }
    case 'en_ligne':
      // Rien à faire tant que la fin n'approche pas : les candidatures ont leur propre colonne (retour PO, L6).
      return termineBientot(o) ? { label: 'Prolonger la publication', ecran: offre } : { label: '—' }
    case 'hors_ligne':
      return { label: 'Remettre en ligne', ecran: { ...offre, section: 'remettre' } }
    case 'archivee':
      return { label: '—' }
  }
}

/** Responsable du recrutement (ou, à défaut, la personne qui a créé l'offre). */
export function responsable(o: Offre): string {
  return o.responsables?.join(', ') || o.equipe.find(m => m.role === 'Responsable')?.nom || o.creePar || '—'
}

export function responsables(o: Offre): string[] {
  if (o.responsables?.length) {
    return o.responsables
  }
  const r = o.equipe.find(m => m.role === 'Responsable')?.nom || o.creePar
  return r ? [r] : []
}

/**
 * « Dernière activité » (Alice, 30/11/2026), comme dans les autres tableaux de l'app : la date du dernier événement
 * de l'offre (historique d'activité ; pour un brouillon, aussi la dernière modification enregistrée).
 */
/** Les deux statuts d'une offre hors ligne : mise en pause, ou date de fin passée. */
export function publicationTerminee(o: Offre): boolean {
  return o.etat === 'retiree' && Boolean(o.dateFin) && o.dateFin < aujourdhui()
}
export function statutHorsLigne(o: Offre): { label: string, type: 'warning' | 'info' } {
  return publicationTerminee(o) ? { label: 'Publication terminée', type: 'info' } : { label: 'En pause', type: 'warning' }
}
/** Date depuis laquelle l'offre est hors ligne : date de fin si elle est passée, sinon date de mise en pause. */
export function dateHorsLigne(o: Offre): string {
  return publicationTerminee(o) ? dateLongue(o.dateFin) : o.retireeLe ?? ''
}

/**
 * Colonne « Statut » de l'onglet Hors ligne (Alice, 30/11/2026) : depuis quand. Plus de « créée manuellement /
 * téléversée » dans les listes (retour PO, 01/12/2026) : l'origine est rappelée sur la page de l'offre.
 */
export function statutLigne(o: Offre): { label: string, date?: string } {
  const { label } = statutHorsLigne(o)
  if (publicationTerminee(o)) {
    return { label }
  }
  const date = dateHorsLigne(o)
  const iso = dateTri(date)
  // Date courte (« 28 nov. 2026 »), comme dans les autres colonnes.
  return { label, date: `depuis ${/^\d{4}-\d{2}-\d{2}$/.test(iso) ? `le ${dateCourte(iso)}` : le(date)}` }
}

export function derniereActivite(o: Offre): string {
  const dates = [...o.historique.map(h => h.date), ...(o.etat === 'brouillon' && o.modifieLe ? [o.modifieLe] : [])]
  return dates.reduce((max, d) => (dateTri(d) > dateTri(max) ? d : max), dates[0] ?? o.modifieLe)
}

// --- Actions à faire depuis « Mes offres d'emploi » (Alice, 25/11/2026) ---

export type TypeAction = 'continuer' | 'publier' | 'prolonger' | 'demander' | 'autoriser'

/**
 * Action à mettre en avant pour une offre, ou rien. Sans autorisation, « publier une offre validée » devient
 * « publier une offre prête » : en préparation, tous les champs obligatoires remplis.
 */
export function actionOffre(o: Offre, peutPublier = true): { type: TypeAction, label: string, ecran: Ecran } | null {
  if (o.etat === 'brouillon') {
    if (db.organisme.validationActive) {
      if (aValiderParMoi(o)) {
        return { type: 'autoriser', label: 'Vérifier', ecran: { nom: 'offre', id: o.id } }
      }
      if (o.validationEtat === 'refusee' || !peutCreer()) {
        return null
      }
      if (o.validationEtat === 'non_demandee') {
        return socleComplet(o) && !o.correction
          ? { type: 'demander', label: 'Demander l\'autorisation', ecran: { nom: 'offre', id: o.id, section: 'demander' } }
          : { type: 'continuer', label: o.correction ? 'Corriger' : 'Compléter', ecran: { nom: 'rediger', id: o.id } }
      }
    }
    if (champsObligatoires(o).some(c => !c.ok)) {
      return { type: 'continuer', label: 'Compléter', ecran: { nom: 'rediger', id: o.id } }
    }
    if (db.organisme.validationActive && o.validationEtat === 'en_attente') {
      return null
    }
    return peutPublier ? { type: 'publier', label: db.organisme.validationActive ? 'Publier' : 'Vérifier et publier', ecran: ecranApercu(o) } : null
  }
  if (termineBientot(o) && peutPublier && !verrouillee(o)) {
    return { type: 'prolonger', label: 'Prolonger', ecran: { nom: 'offre', id: o.id, section: 'prolonger' } }
  }
  return null
}

/** Sous-statut d'une offre en préparation (colonne « Statut » de l'onglet En préparation). Plus tard : À valider, Validée… */
export function etatPreparation(o: Offre): string {
  if (!db.organisme.validationActive) {
    return champsObligatoires(o).some(c => !c.ok) ? 'Brouillon' : 'Prête à publier'
  }
  switch (o.validationEtat) {
    case 'en_attente':
      return 'En attente d\'autorisation'
    case 'refusee':
      return 'Refusée'
    case 'validee':
      return champsObligatoires(o).some(c => !c.ok) ? 'Autorisée' : 'Prête à publier'
    default:
      return o.correction ? 'Correction demandée' : 'Brouillon'
  }
}

/**
 * Suppression d'un brouillon (ticket #3017, Alice, 30/12/2026) : superviseur et agents qui rédigent, pour une offre jamais
 * publiée. Avec autorisation, seulement tant que la demande n'est pas envoyée.
 */
export function peutSupprimer(o: Offre): boolean {
  return o.etat === 'brouillon' && peutCreer() && (!db.organisme.validationActive || o.validationEtat === 'non_demandee')
}
