// Étapes de l'offre (retour Alice du 25/11/2026) : deux grandes parties, chacune découpée en étapes.
// Les mêmes étapes servent au formulaire de création (une page par étape) et aux blocs de la page de l'offre.
// Textes d'aide et ordre des étapes : retour Alice du 25/11/2026.
// Retirées : « Informations internes » (France Travail, référence interne), « Étapes de recrutement » et
// « Équipe de recrutement ».
import type { Offre } from './store'

export type PartieOffre = 'organisme' | 'poste' | 'metier' | 'cadre' | 'profil' | 'lieu' | 'interne' | 'demande' | 'mode' | 'formulaire' | 'documents' | 'publication' | 'diffusion'
export type GroupeOffre = 'demande' | 'annonce' | 'interne' | 'candidature' | 'diffusion'

interface Groupe { id: GroupeOffre, titre: string, aide: string, icone: string }

const GROUPE_DEMANDE: Groupe = { id: 'demande', titre: 'Demande d\'autorisation', aide: 'Ce sur quoi les valideurs se prononcent. Jamais publié tel quel.', icone: 'ri:shield-check-line' }

const GROUPES_BASE: Groupe[] = [
  { id: 'annonce', titre: 'Annonce visible du candidat', aide: 'Ce que liront les candidats sur Choisir le Service Public.', icone: 'ri:eye-line' },
  { id: 'candidature', titre: 'Formulaire de candidature', aide: 'Comment les candidats postulent, et ce que vous leur demandez.', icone: 'ri:settings-3-line' },
  // Partie 3 (revue UI équipe, 27/11/2026) : où l'offre est diffusée et où arrivent les candidatures.
  { id: 'diffusion', titre: 'Diffusion de l\'offre', aide: 'Où l\'offre est publiée, et jusqu\'à quand.', icone: 'ri:megaphone-line' },
]
/** Parties de la story affichée (remplies en place par `choisirPlacement`). */
export const GROUPES: Groupe[] = [...GROUPES_BASE]

interface Etape { id: PartieOffre, groupe: GroupeOffre, titre: string, aide: string }

const ETAPES_CLASSIQUES: Etape[] = [
  // Le métier est dans « Le poste », avant le descriptif ; le profil en étape 2 ; nombre de postes et statut en tête du
  // cadre (Alice, 11/12/2026).
  { id: 'poste', groupe: 'annonce', titre: 'Le poste', aide: 'Ce que les candidats liront en premier.' },
  { id: 'profil', groupe: 'annonce', titre: 'Le profil recherché', aide: 'Permet aux candidats de se projeter dans le poste.' },
  { id: 'cadre', groupe: 'annonce', titre: 'Le cadre du recrutement', aide: 'Indique aux candidats les conditions d\'accès au poste.' },
  // Environnement après le cadre (Alice, 10/12/2026).
  { id: 'lieu', groupe: 'annonce', titre: 'L\'environnement de travail', aide: 'Permet aux candidats de mieux connaître leur futur employeur.' },
  // En tête de la partie (Alice, 16/12/2026) : dans l'ATS, par courriel ou sur une autre plateforme.
  { id: 'mode', groupe: 'candidature', titre: 'Mode de candidature', aide: 'Choisissez où les candidats envoient leur candidature.' },
  // Documents d'abord : le plus utilisé (CV, lettre de motivation) ; les questions ensuite (retour PO, 27/11/2026).
  { id: 'documents', groupe: 'candidature', titre: 'Documents', aide: 'Pièces que les candidats joignent à leur candidature.' },
  { id: 'formulaire', groupe: 'candidature', titre: 'Questions', aide: 'Questions posées au candidat au moment où il postule.' },
  // Deux étapes (Alice, 03/12/2026) : la publication sur Choisir le Service Public, obligatoire, puis la multidiffusion.
  { id: 'publication', groupe: 'diffusion', titre: 'Publication sur Choisir le Service Public', aide: 'Choisissez la date de fin de publication.' },
  { id: 'diffusion', groupe: 'diffusion', titre: 'Multidiffusion', aide: 'Cochez les autres sites où diffuser aussi l\'offre.' },
]

// Partie 1 « en entonnoir » (retours tests, Alice 10/12/2026) : du plus général, le cadre du recrutement, au plus
// particulier, le candidat recherché, en 4 étapes. Parties 2 et 3 inchangées.
const ETAPES_ENTONNOIR: Etape[] = [
  // Étape « L'organisme » retirée (retours équipe, Alice 10/12/2026) : la présentation vient des Paramètres de
  // l'organisme et reste dans l'annonce, sans étape dans le parcours.
  // Service recruteur, cadre du recrutement et lieu du service dans une même étape (Alice, 10/12/2026).
  { id: 'cadre', groupe: 'annonce', titre: 'Le cadre du recrutement', aide: 'L\'intitulé de l\'offre, le service qui recrute, les conditions d\'accès au poste.' },
  // Le poste et ses conditions de travail (Alice, 10/12/2026).
  { id: 'metier', groupe: 'annonce', titre: 'Le métier', aide: 'Les compétences proposées décrivent aux candidats ce qui est attendu.' },
  // Le poste : missions, lieu d'exercice et conditions de travail ; l'intitulé est dans le cadre (Alice, 10/12/2026).
  { id: 'poste', groupe: 'annonce', titre: 'Le poste', aide: 'Les missions, le lieu d\'exercice et les conditions de travail.' },
  { id: 'profil', groupe: 'annonce', titre: 'Le profil recherché', aide: 'Permet aux candidats de se projeter dans le poste.' },
  // En tête de la partie (Alice, 16/12/2026) : dans l'ATS, par courriel ou sur une autre plateforme.
  { id: 'mode', groupe: 'candidature', titre: 'Mode de candidature', aide: 'Choisissez où les candidats envoient leur candidature.' },
  // Documents d'abord : le plus utilisé (CV, lettre de motivation) ; les questions ensuite (retour PO, 27/11/2026).
  { id: 'documents', groupe: 'candidature', titre: 'Documents', aide: 'Pièces que les candidats joignent à leur candidature.' },
  { id: 'formulaire', groupe: 'candidature', titre: 'Questions', aide: 'Questions posées au candidat au moment où il postule.' },
  // Deux étapes (Alice, 03/12/2026) : la publication sur Choisir le Service Public, obligatoire, puis la multidiffusion.
  { id: 'publication', groupe: 'diffusion', titre: 'Publication sur Choisir le Service Public', aide: 'Choisissez la date de fin de publication.' },
  { id: 'diffusion', groupe: 'diffusion', titre: 'Multidiffusion', aide: 'Cochez les autres sites où diffuser aussi l\'offre.' },
]

export type OrdreEtapes = 'classique' | 'entonnoir'
/** Ordre des étapes de la story affichée ; ETAPES_OFFRE est remplie en place pour garder une seule liste partout. */
export const ordreEtapes: { valeur: OrdreEtapes } = { valeur: 'classique' }
export const ETAPES_OFFRE: Etape[] = [...ETAPES_CLASSIQUES]
export function choisirOrdre(ordre: OrdreEtapes) {
  ordreEtapes.valeur = ordre
  ETAPES_OFFRE.splice(0, ETAPES_OFFRE.length, ...(ordre === 'entonnoir' ? ETAPES_ENTONNOIR : ETAPES_CLASSIQUES))
}

/** Étapes d'une offre : hors ATS, ni « Documents » ni « Questions » (Alice, 16/12/2026). Les numéros suivent. */
export function etapesDe(o: Offre): Etape[] {
  return o.modeCandidature === 'ats' ? ETAPES_OFFRE : ETAPES_OFFRE.filter(e => e.id !== 'documents' && e.id !== 'formulaire')
}

export function groupeDe(partie: PartieOffre) {
  return GROUPES.find(g => g.id === ETAPES_OFFRE.find(e => e.id === partie)!.groupe)!
}

// --- Où le demandeur trouve le socle de la demande d'autorisation (Alice, 11/12/2026) ---
// « sur_place » (variante 1) : les champs du socle restent dans leurs étapes, marqués ; le motif et les références du
// poste sont à la fin du « Cadre du recrutement » (Alice, 11/12/2026 : plus de partie « Informations internes »).
// Le panneau « Demande d'autorisation » dit ce qui manque.
// « en_tete » (variante 2) : une première étape « Demande d'autorisation » réunit le socle et les informations internes.
export type PlacementSocle = 'sur_place' | 'en_tete'
export const placementSocle: { valeur: PlacementSocle } = { valeur: 'sur_place' }

const ETAPE_DEMANDE: Etape = { id: 'demande', groupe: 'demande', titre: 'Le recrutement à autoriser', aide: 'Les informations sur lesquelles les valideurs se prononcent. Une fois remplies, vous pouvez demander l\'autorisation.' }

export function choisirPlacement(p: PlacementSocle) {
  placementSocle.valeur = p
  const etapes = [...ETAPES_CLASSIQUES]
  if (p === 'sur_place') {
    GROUPES.splice(0, GROUPES.length, ...GROUPES_BASE)
  }
  else {
    etapes.unshift(ETAPE_DEMANDE)
    GROUPES.splice(0, GROUPES.length, GROUPE_DEMANDE, ...GROUPES_BASE)
  }
  ordreEtapes.valeur = 'classique'
  ETAPES_OFFRE.splice(0, ETAPES_OFFRE.length, ...etapes)
}
