// Étapes de l'offre (retour Alice du 25/11/2026) : deux grandes parties, chacune découpée en étapes.
// Les mêmes étapes servent au formulaire de création (une page par étape) et aux blocs de la page de l'offre.
// Textes d'aide et ordre des étapes : retour Alice du 25/11/2026.
// Retirées : « Informations internes » (France Travail, référence interne), « Étapes de recrutement » et
// « Équipe de recrutement ».

export type PartieOffre = 'organisme' | 'poste' | 'metier' | 'cadre' | 'profil' | 'lieu' | 'formulaire' | 'documents' | 'publication' | 'diffusion'
export type GroupeOffre = 'annonce' | 'candidature' | 'diffusion'

export const GROUPES: { id: GroupeOffre, titre: string, aide: string, icone: string }[] = [
  { id: 'annonce', titre: 'Annonce visible du candidat', aide: 'Ce que liront les candidats sur Choisir le Service Public.', icone: 'ri:eye-line' },
  { id: 'candidature', titre: 'Formulaire de candidature', aide: 'Ce que vous demandez aux candidats quand ils postulent. Les candidatures arrivent dans l\'ATS.', icone: 'ri:settings-3-line' },
  // Partie 3 (revue UI équipe, 27/11/2026) : où l'offre est diffusée et où arrivent les candidatures.
  { id: 'diffusion', titre: 'Diffusion de l\'offre', aide: 'Où l\'offre est publiée, et jusqu\'à quand.', icone: 'ri:megaphone-line' },
]

interface Etape { id: PartieOffre, groupe: GroupeOffre, titre: string, aide: string }

const ETAPES_CLASSIQUES: Etape[] = [
  { id: 'poste', groupe: 'annonce', titre: 'Le poste', aide: 'Ce que les candidats liront en premier.' },
  { id: 'cadre', groupe: 'annonce', titre: 'Le cadre du recrutement', aide: 'Indique aux candidats les conditions d\'accès au poste.' },
  // Environnement après le cadre (Alice, 10/12/2026) : ce que l'employeur propose (poste, cadre, conditions), puis ce
  // qu'il attend du candidat (métier, profil).
  { id: 'lieu', groupe: 'annonce', titre: 'L\'environnement de travail', aide: 'Permet aux candidats de mieux connaître leur futur employeur.' },
  { id: 'metier', groupe: 'annonce', titre: 'Le métier', aide: 'Les compétences proposées décrivent aux candidats ce qui est attendu.' },
  { id: 'profil', groupe: 'annonce', titre: 'Le profil recherché', aide: 'Permet aux candidats de se projeter dans le poste.' },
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

export function groupeDe(partie: PartieOffre) {
  return GROUPES.find(g => g.id === ETAPES_OFFRE.find(e => e.id === partie)!.groupe)!
}
