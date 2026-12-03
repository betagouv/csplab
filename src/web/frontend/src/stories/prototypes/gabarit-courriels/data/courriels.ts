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
  // Textes selon le rôle attribué : remplacent `avant` quand un rôle est choisi.
  roles?: { libelle: string, avant: string[] }[]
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

// Droits repris des descriptions de l'application (organismes/constants/organisme.ts) ; droits sur les offres
// d'après le prototype offre-sans-autorisation (retour PO du 02/12/2026).
const INVITATION_ORGANISME = `Vous avez reçu une invitation à rejoindre l’organisme **${ORGANISME}** sur l’ATS CSPLab.`
const AGENT = 'Vous aurez le rôle d’Agent : vous pourrez accéder à l’espace de l’organisme et participer aux recrutements dont vous ferez partie'

const ROLES_ORGANISME = [
  { libelle: 'Superviseur', avant: [INVITATION_ORGANISME, 'Vous aurez le rôle de Superviseur : vous pourrez administrer l’organisme, inviter des utilisateurs, attribuer les responsables des recrutements et gérer toutes les offres d’emploi.'] },
  { libelle: 'Agent', avant: [INVITATION_ORGANISME, `${AGENT}.`] },
  { libelle: 'Agent qui rédige', avant: [INVITATION_ORGANISME, `${AGENT}, ainsi que rédiger les offres d’emploi.`] },
  { libelle: 'Agent qui rédige et publie', avant: [INVITATION_ORGANISME, `${AGENT}, ainsi que rédiger et publier les offres d’emploi.`] },
]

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
    objet: `Rejoignez l’organisme ${ORGANISME} sur ATS CSPLab`,
    apercu: 'Activez votre compte pour accéder à votre espace.',
    avant: ROLES_ORGANISME[0]!.avant,
    roles: ROLES_ORGANISME,
    bouton: 'Activer mon compte',
    lien: `${SITE}/exemple/organisme`,
    apres: ['Ce lien est personnel et ne fonctionne qu’une fois. Si vous n’attendiez pas cette invitation, ignorez ce message.'],
  },
  {
    ...membre,
    id: 'recrutement',
    libelle: 'Invitation recrutement',
    objet: `Suivez le recrutement ${OFFRE} sur ATS CSPLab`,
    apercu: 'Accédez au recrutement et à ses candidatures.',
    avant: [
      `Vous avez reçu une invitation à rejoindre l’équipe de recrutement pour l’offre **${OFFRE}** au sein de l’organisme ${ORGANISME}.`,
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
    objet: `Candidature reçue : ${OFFRE}`,
    apercu: 'Suivez son avancement dans votre espace candidat.',
    avant: [
      `Votre candidature à l’offre **${OFFRE}** pour l’employeur ${ORGANISME} a bien été reçue le 12 septembre 2026.`,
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
    avant: [`Vous avez reçu un nouveau message concernant votre candidature à l’offre **${OFFRE}** pour l’employeur ${ORGANISME}.`],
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
    avant: [`Camille Martin a répondu à votre message concernant sa candidature à l’offre **${OFFRE}**.`],
    bouton: 'Voir la réponse',
    lien: `${SITE}/exemple/reponse`,
    apres: [],
  },
]
