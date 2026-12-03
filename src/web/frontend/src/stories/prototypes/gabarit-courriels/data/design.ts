import type { CourrielId } from './courriels'

// Mode design : étiquette, titre et illustration du bandeau, par courriel.
// Titres proposés par Claude, absents des tickets.

export interface Design {
  etiquette: string
  titre: string
}

export const DESIGN: Record<CourrielId, Design> = {
  organisme: { etiquette: 'Invitation', titre: 'Bienvenue dans votre organisme' },
  recrutement: { etiquette: 'Invitation', titre: 'Une équipe de recrutement vous attend' },
  accuse: { etiquette: 'Candidature', titre: 'Votre candidature est bien arrivée' },
  message: { etiquette: 'Message', titre: 'Un recruteur vous a écrit' },
  reponse: { etiquette: 'Message', titre: 'Camille Martin vous a répondu' },
}
