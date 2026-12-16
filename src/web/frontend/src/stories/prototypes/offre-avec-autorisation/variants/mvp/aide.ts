// Aide à la rédaction, simulée par des règles simples (pas d'IA) : un conseil par champ,
// et au plus une alerte discrète quand une information essentielle manque ou qu'un texte est difficile.

import type { InjectionKey, Ref } from 'vue'
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { inject, reactive, ref } from 'vue'
import { ordreEtapes, placementSocle } from './etapes'
import { aujourdhui, aValiderParMoi, avecDateVacance, champsACorriger, corrections, plusJours, plusUnMois, SOCLE } from './store'

export type EtapeFormulaire = 'annonce' | 'candidature' | 'parametres' | 'publication'

export type Champ = 'titre' | 'categorie' | 'presentation' | 'missions' | 'profil' | 'competences' | 'conditions' | 'lieu' | 'remuneration' | 'metier' | 'commentaireValideurs' | 'cycleTravail'

export const CONSEILS: Record<Champ, { conseil: string, exemple?: string }> = {
  titre: {
    conseil: 'Un intitulé compris hors de l\'administration, sans sigle ni code interne.',
    exemple: '« Gestionnaire de paie (H/F) » plutôt que « Gest. paie BRH/SG ».',
  },
  categorie: {
    conseil: 'Catégorie statutaire du poste (A, B ou C).',
  },
  presentation: {
    conseil: '2 ou 3 phrases : l\'équipe, la finalité du poste, ce qui le rend intéressant.',
    exemple: '« Rejoignez la cellule paie : 5 personnes qui garantissent chaque mois la rémunération de 900 agents. »',
  },
  missions: {
    conseil: 'Décrivez le quotidien concret, une mission par ligne, en commençant par un verbe.',
    exemple: '« - Vous préparez et contrôlez les éléments de paie »',
  },
  profil: {
    conseil: 'Décrivez la personne recherchée plutôt que la fiche de poste ; restez ouvert aux parcours variés.',
  },
  competences: {
    conseil: 'Proposées par le métier choisi : retirez celles qui ne s\'appliquent pas, ajoutez les autres.',
  },
  conditions: {
    conseil: 'Horaires, déplacements, et toute sujétion liée au cycle de travail (nuit, week-end, astreintes).',
  },
  metier: {
    conseil: 'Un seul métier, choisi dans le référentiel RMFP+. Ses compétences s\'ajoutent à l\'annonce.',
  },
  commentaireValideurs: {
    conseil: 'Contexte utile aux valideurs ; il n\'est jamais publié.',
    exemple: '« Remplacement à l\'identique, poste budgété sur le BOP 217. »',
  },
  cycleTravail: {
    conseil: 'Reste interne. S\'il crée des sujétions (nuit, week-end, astreintes), indiquez-les aussi dans les conditions particulières de l\'annonce.',
  },
  lieu: {
    conseil: 'Ville et site, accès, télétravail : des informations décisives pour les candidats.',
  },
  remuneration: {
    conseil: 'Une fourchette ou une indication : c\'est l\'une des informations les plus recherchées.',
  },
}

const SIGLES = /\b[A-Z]{2}[A-Za-z]*\b/g

function sigles(texte: string): string[] {
  return [...new Set((texte.match(SIGLES) ?? []).filter(s => !['H/F', 'CDD', 'CDI'].includes(s)))]
}

function phrasesLongues(texte: string): boolean {
  return texte.split(/[.!?\n]/).some(p => p.trim().split(/\s+/).length > 35)
}

/** Une seule alerte par champ, la plus utile. `info` = rappel, `attention` = à corriger avant publication. */
export function alerte(o: Offre, champ: Champ): { niveau: 'info' | 'attention', texte: string } | null {
  switch (champ) {
    case 'titre': {
      if (!o.titre.trim()) {
        return { niveau: 'attention', texte: 'Le titre est nécessaire.' }
      }
      const s = sigles(o.titre)
      if (s.length) {
        return { niveau: 'info', texte: `Sigle peu compréhensible : ${s.join(', ')}.` }
      }
      return o.titre.length > 70 ? { niveau: 'info', texte: 'Titre long : il risque d\'être tronqué sur les sites d\'emploi.' } : null
    }
    case 'presentation': {
      if (!o.presentation.trim()) {
        return { niveau: 'info', texte: 'Une courte présentation aide le candidat à se projeter.' }
      }
      const s = sigles(o.presentation)
      return s.length ? { niveau: 'info', texte: `Sigles à expliciter pour un candidat : ${s.join(', ')}.` } : null
    }
    case 'profil': {
      const s = sigles(o.profil)
      return s.length ? { niveau: 'info', texte: `Sigles à expliciter : ${s.join(', ')}.` } : null
    }
    case 'missions': {
      if (!o.missions.trim()) {
        return { niveau: 'attention', texte: 'Les missions sont nécessaires.' }
      }
      const s = sigles(o.missions)
      if (s.length) {
        return { niveau: 'info', texte: `Texte repris d'un document interne ? Sigles à expliciter : ${s.join(', ')}.` }
      }
      return phrasesLongues(o.missions) ? { niveau: 'info', texte: 'Phrase très longue : découpez-la en missions courtes.' } : null
    }
    case 'competences':
      return o.competences.length > 8 ? { niveau: 'info', texte: `${o.competences.length} compétences : gardez les plus importantes pour ne pas décourager.` } : null
    case 'lieu':
      return o.lieu.trim() ? null : { niveau: 'attention', texte: 'Le lieu est nécessaire.' }
    case 'remuneration':
      return o.remuneration.trim() ? null : { niveau: 'info', texte: 'Information très attendue par les candidats.' }
    default:
      return null
  }
}

/**
 * Ce qui empêche de publier : l'annonce complète (article D311-8), le mode de candidature et des dates
 * valides. C'est le seul moment où les champs obligatoires sont contrôlés.
 */
export function manquesPublication(o: Offre): { etape: EtapeFormulaire, label: string }[] {
  return champsObligatoires(o).filter(c => !c.ok).map(({ etape, label }) => ({ etape, label: label.charAt(0).toLowerCase() + label.slice(1) }))
}

export function courrielValide(v?: string): boolean {
  return /^[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+$/.test(v?.trim() ?? '')
}
export function lienValide(v?: string): boolean {
  return /^https?:\/\/[^\s/.]+(?:\.[^\s/.]+)+(?:\/\S*)?$/.test(v?.trim() ?? '')
}

/** Champs obligatoires applicables à cette offre (certains dépendent d'autres réponses), remplis ou non. */
export function champsObligatoires(o: Offre): { etape: EtapeFormulaire, partie: PartieOffre, label: string, ok: boolean, invalide: boolean }[] {
  const lieux = o.lieux ?? []
  const entonnoir = ordreEtapes.valeur === 'entonnoir'
  // Variante 2 : les champs du socle passent dans la première étape « Le recrutement à autoriser » (Alice, 11/12/2026).
  const enTete = placementSocle.valeur === 'en_tete'
  const s = (partie: PartieOffre): PartieOffre => (enTete ? 'demande' : partie)
  // [étape, applicable, rempli, libellé, renseigné mais à corriger]. « À corriger » est distinct de « vide » dans le
  // suivi des étapes (retours tests, 09/12/2026).
  const liste: [PartieOffre, boolean, boolean, string, boolean?][] = [
    // Entonnoir : l'intitulé est la première question du cadre du recrutement (Alice, 10/12/2026).
    [s(entonnoir ? 'cadre' : 'poste'), true, Boolean(o.titre.trim()), 'Intitulé de l\'offre'],
    ['poste', true, Boolean(o.missions.trim()), 'Descriptif du poste'],
    // Parcours 2 : le métier est dans « Le poste » (Alice, 11/12/2026).
    [s(entonnoir ? 'metier' : 'poste'), true, Boolean(o.metier), 'Métier'],
    ['cadre', true, Boolean(o.ouvertA.length), 'Nature de l\'emploi'],
    // Statut du poste, nombre de postes et date de vacance dans le cadre du recrutement (Alice, 11/12/2026).
    [s('cadre'), true, Boolean(o.statutPoste), 'Statut du poste'],
    // Nombre de postes : obligatoire, 1 par défaut (Alice, 10/12/2026). Date de vacance : « date non connue »
    // possible pour un poste susceptible d'être vacant.
    [s('cadre'), true, Number(o.nbPostes) >= 1, 'Nombre de postes'],
    [s('cadre'), avecDateVacance(o), Boolean(o.dateVacance) || Boolean(o.dateVacanceInconnue), 'Date de vacance'],
    [s('cadre'), true, Boolean(o.categorie), 'Catégorie'],
    // Motif de recrutement : le seul champ interne du socle (doc PO, section 4).
    [enTete ? 'demande' : 'cadre', true, Boolean(o.motifRecrutement), 'Motif de recrutement'],
    ['cadre', o.ouvertA.includes('contractuel'), Boolean(o.fondementJuridique), 'Fondement juridique du contrat'],
    ['profil', Boolean(o.languesListe?.some(l => l.langue.trim())), !o.languesListe?.some(l => l.langue.trim() && !l.niveau), 'Niveau de langue', true],
    // Ordre « en entonnoir » : la quotité et les lieux d'exercice passent dans « Le poste » (Alice, 10/12/2026).
    [entonnoir ? 'poste' : 'lieu', true, Boolean(o.tempsTravail), 'Quotité du poste'],
    // En entonnoir, la présentation de l'organisme vient des Paramètres de l'organisme (marque employeur) : elle n'est
    // pas à remplir par l'agent.
    ['lieu', !entonnoir, Boolean(o.descriptifEmployeur.trim()), 'Descriptif de l\'employeur'],
    [entonnoir ? 'poste' : 'lieu', !o.sansLieuFixe, lieux.length > 0 && lieux.every(l => l.geo), 'Lieu (adresse géolocalisée)'],
    // Mode de candidature (Alice, 16/12/2026) : « Dans l'ATS » par défaut ; sinon une adresse ou un lien valide.
    ['mode', true, Boolean(o.modeCandidature), 'Mode de candidature'],
    ['mode', o.modeCandidature === 'courriel', courrielValide(o.courrielCandidature), 'Adresse électronique pour postuler', Boolean(o.courrielCandidature?.trim())],
    ['mode', o.modeCandidature === 'externe', lienValide(o.urlCandidature), 'Lien pour postuler', Boolean(o.urlCandidature?.trim())],
    // Avant la première publication seulement ; ensuite la date se change avec « Prolonger ».
    ['publication', o.etat === 'brouillon', !manquesDates(o).length, 'Date de fin de publication', Boolean(o.dateFin)],
  ]
  // Champ visé par une correction du valideur, pas encore modifié : « à corriger », il bloque la demande et l'étape
  // n'est plus complète (Alice, 11/12/2026).
  const aCorriger = new Set(champsACorriger(o))
  return liste.filter(([, a]) => a).map(([partie, , rempli, label, renseigne]) => {
    const corriger = aCorriger.has(label)
    const ok = rempli && !corriger
    return { etape: partie === 'mode' || partie === 'formulaire' || partie === 'documents' || partie === 'publication' || partie === 'diffusion' ? 'candidature' as const : 'annonce' as const, partie, label, ok, invalide: corriger || (!ok && Boolean(renseigne)) }
  })
}

/** Champs d'une étape visés par une correction : « À corriger : nombre de postes » (Alice, 16/12/2026), ou rien. */
export function aCorrigerDans(o: Offre, partie: PartieOffre): string {
  const vises = champsACorriger(o)
  const l = champsObligatoires(o).filter(c => c.partie === partie && vises.includes(c.label)).map(c => c.label)
  return l.length ? `À corriger : ${l.join(', ').toLowerCase()}` : ''
}

/** Message d'erreur des champs visés par une correction, par libellé : ce que demande le valideur. */
export function messagesCorrection(o: Offre): Map<string, string> {
  return new Map(corrections(o).filter(c => !c.fait).map(c => [c.label, `À corriger${c.commentaire ? ` : « ${c.commentaire} »` : ''} (${o.correction!.par}, ${o.correction!.nom})`]))
}

/** Les champs du socle, remplis ou non, avec l'étape où ils se trouvent (dans l'ordre du formulaire). */
export function champsSocle(o: Offre): { partie: PartieOffre, label: string, ok: boolean }[] {
  const libelles = new Set(SOCLE.map(c => c.label))
  return champsObligatoires(o).filter(c => libelles.has(c.label)).map(({ partie, label, ok }) => ({ partie, label, ok }))
}

/**
 * Tentative de publication par offre (retour PO, F6) : les erreurs ne s'affichent qu'après avoir essayé de publier.
 * Avant, rien n'est contrôlé et on peut enregistrer un brouillon incomplet.
 */
export const tentatives = reactive(new Set<string>())

/**
 * « Enregistrer et continuer » avec des champs obligatoires vides (Alice, 10/12/2026) : une fois « Afficher les champs »
 * choisi, ou l'étape quittée quand même, ses champs manquants s'affichent en erreur. Le parcours fournit leurs libellés ;
 * ChampSimple et ChampOffre s'affichent en erreur quand leur libellé (ou `cle`) en fait partie.
 */
export const CLE_MANQUANTS: InjectionKey<Ref<Set<string>>> = Symbol('champsManquants')
/** Champs à corriger à la demande d'un valideur : libellé → message d'erreur (Alice, 11/12/2026). */
export const CLE_CORRECTION: InjectionKey<Ref<Map<string, string>>> = Symbol('champsACorriger')
export function useCorrection(): Ref<Map<string, string>> {
  return inject(CLE_CORRECTION, ref(new Map<string, string>()))
}
export function useManquants(): Ref<Set<string>> {
  return inject(CLE_MANQUANTS, ref(new Set<string>()))
}
/**
 * Champs verrouillés pendant l'attente d'autorisation (Alice, 16/12/2026) : seulement ceux que les valideurs examinent ;
 * le demandeur peut compléter le reste de l'annonce. La famille suit le métier : la changer le viderait.
 */
export const CLE_VERROUS: InjectionKey<Ref<Set<string>>> = Symbol('champsVerrouilles')
export function useVerrous(): Ref<Set<string>> {
  return inject(CLE_VERROUS, ref(new Set<string>()))
}
export function champsVerrouilles(o: Offre): Set<string> {
  return new Set(o.etat === 'brouillon' && o.validationEtat === 'en_attente' && !aValiderParMoi(o)
    ? [...SOCLE.map(c => c.label), 'Famille (référentiel RMFP+)', 'Agent remplacé ou renouvelé', 'Motif de départ']
    : [])
}
/** Étapes déjà contrôlées, par offre : `${id}:${partie}`. */
export const etapesControlees = reactive(new Set<string>())
export const MESSAGE_OBLIGATOIRE = 'Ce champ est obligatoire.'

/** Ce qui manque à l'offre pour être publiée, date de fin comprise (choisie en partie 3 : Alice, 03/12/2026). */
export function manquesAnnonce(o: Offre): { etape: EtapeFormulaire, label: string }[] {
  return manquesPublication(o)
}

/** Date de fin au moins un mois après la mise en ligne (aujourd'hui), sauf urgence (D311-2). */
export function manquesDates(o: Offre): string[] {
  const debut = aujourdhui()
  if (!o.dateFin) {
    return ['Indiquez la date de fin de publication.']
  }
  if (o.dateFin <= debut) {
    return ['La date de fin doit être après aujourd\'hui.']
  }
  if (!o.urgence && o.dateFin < plusUnMois(debut)) {
    return ['Au moins un mois après aujourd\'hui, sauf recrutement urgent.']
  }
  // Recrutement urgent : au moins 15 jours de publication (retours tests, 09/12/2026).
  if (o.urgence && o.dateFin < plusJours(debut, 15)) {
    return ['Au moins 15 jours après aujourd\'hui pour un recrutement urgent.']
  }
  return []
}

/** Mise en forme sans changer les mots : éléments séparés par « ; » → puces. */
export function aMettreEnForme(texte: string): boolean {
  return /;\s*(?:\n|$)|;\s+\S/.test(texte) && !/^- /m.test(texte)
}

export function mettreEnForme(texte: string): string {
  const morceaux = texte.split(/\s*;\s*|\n/).map(m => m.trim().replace(/^- /, '').replace(/[.;]$/, '')).filter(Boolean)
  if (morceaux.length < 2) {
    return texte
  }
  const maj = (m: string) => m.charAt(0).toUpperCase() + m.slice(1)
  return morceaux.map(m => `- ${maj(m)}`).join('\n')
}

/**
 * Avancement d'une étape, en toutes lettres (retour Alice du 25/11/2026) : « 2 champs obligatoires * à remplir »,
 * « Reste 1 champ obligatoire * sur 2 », « Étape complétée », ou « Facultatif » sans champ obligatoire.
 */
export function avancementEtape(total: number, reste: number, invalides = 0): string {
  if (!total) {
    return 'Facultatif'
  }
  if (!reste) {
    return 'Étape complétée'
  }
  const s = (n: number) => (n > 1 ? 's' : '')
  // Un champ rempli mais invalide (date trop proche, langue sans niveau…) : « à corriger », pas « à remplir ».
  if (invalides) {
    return `${invalides} champ${s(invalides)} à corriger`
  }
  return reste === total
    ? `${total} champ${s(total)} obligatoire${s(total)} * à remplir`
    : `Reste ${reste} champ${s(reste)} obligatoire${s(reste)} * sur ${total}`
}
