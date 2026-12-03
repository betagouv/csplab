// Textes des tickets 2383 à 2387, ajustés au ticket 2382 (voir NOTES.md).
// **texte** : mis en gras dans le HTML, sans les astérisques dans le texte brut.

export type CourrielId = 'organisme' | 'recrutement' | 'accuse' | 'message' | 'reponse'

export interface Courriel {
  id: CourrielId
  libelle: string
  destinataire: string
  expediteur: string
  objet: string
  apercu: string
  avant: string[]
  bouton: string
  lien: string
  apres: string[]
  signature: string
}

const ORGANISME = 'Services du Premier ministre'
const OFFRE = 'Chargé de mission RH'
const SITE = 'https://csplab.beta.gouv.fr'

export const URL_DONNEES_PERSONNELLES = `${SITE}/confidentialite`
export const ADRESSE_EXPEDITION = 'notifications@csplab.beta.gouv.fr'

const membre = {
  destinataire: 'Claude Bernard',
  expediteur: 'CSPLab',
  signature: 'L’équipe CSPLab',
}

const candidat = {
  destinataire: 'Camille Martin',
  expediteur: `${ORGANISME} via CSPLab`,
  signature: `L’équipe ${ORGANISME}`,
}

export const COURRIELS: Courriel[] = [
  {
    ...membre,
    id: 'organisme',
    libelle: 'Invitation organisme',
    objet: `Invitation à rejoindre ${ORGANISME}`,
    apercu: 'Activez votre compte pour accéder à votre espace.',
    avant: [`Vous êtes invité à rejoindre l’organisme ${ORGANISME} en tant que Responsable organisme sur l’ATS CSPLab.`],
    bouton: 'Activer mon compte',
    lien: `${SITE}/exemple/organisme`,
    apres: ['Ce lien est personnel et ne fonctionne qu’une fois. Si vous n’attendiez pas cette invitation, ignorez ce message.'],
  },
  {
    ...membre,
    id: 'recrutement',
    libelle: 'Invitation recrutement',
    objet: `Invitation à rejoindre l’équipe du recrutement ${OFFRE} de ${ORGANISME}`,
    apercu: 'Accédez au recrutement et à ses candidatures.',
    avant: [
      `Vous êtes invité à rejoindre l’équipe de recrutement pour l’offre **${OFFRE}** au sein de l’organisme ${ORGANISME}.`,
      // Droits repris de la description du rôle dans l'application (equipe-recrutement.ts).
      'Vous aurez le rôle de Recruteur : vous pourrez faire avancer les candidatures, communiquer avec les candidats et gérer le processus de recrutement.',
    ],
    bouton: 'Accéder au recrutement',
    lien: `${SITE}/exemple/recrutement`,
    apres: ['Ce lien est personnel. Si vous n’attendiez pas cette invitation, ignorez ce message.'],
  },
  {
    ...candidat,
    id: 'accuse',
    libelle: 'Accusé de réception',
    objet: `Candidature reçue : ${OFFRE}, ${ORGANISME}`,
    apercu: 'Suivez son avancement dans votre espace candidat.',
    avant: [
      `Votre candidature à l’offre ${OFFRE} (${ORGANISME}) a bien été reçue le 12 septembre 2026.`,
      'Vous pouvez suivre son avancement et échanger avec le recruteur depuis votre espace candidat.',
    ],
    bouton: 'Suivre ma candidature',
    lien: `${SITE}/exemple/candidature`,
    apres: [],
  },
  {
    ...candidat,
    id: 'message',
    libelle: 'Nouveau message',
    objet: `Nouveau message : ${OFFRE}`,
    apercu: 'Connectez-vous à votre espace candidat pour le lire.',
    avant: [`Vous avez reçu un nouveau message concernant votre candidature à l’offre ${OFFRE} (${ORGANISME}).`],
    bouton: 'Lire le message',
    lien: `${SITE}/exemple/message`,
    apres: ['Pour répondre, utilisez votre espace candidat.'],
  },
  {
    ...membre,
    id: 'reponse',
    libelle: 'Réponse du candidat',
    objet: `Réponse de Camille Martin : ${OFFRE}`,
    apercu: 'Consultez sa réponse dans la messagerie du recrutement.',
    avant: [`Camille Martin a répondu à votre message concernant sa candidature à l’offre ${OFFRE}.`],
    bouton: 'Voir la réponse',
    lien: `${SITE}/exemple/reponse`,
    apres: [],
  },
]
