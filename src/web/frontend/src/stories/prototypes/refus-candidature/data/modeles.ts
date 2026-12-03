// Modèles de message de refus réglés par l'organisme (fictifs). {prenom}, {nom} et {offre} sont remplacés pour chaque
// candidat. Le modèle proposé d'office dépend de l'étape d'où vient la candidature.

export interface Destinataire { uuid: string, prenom: string, nom: string, offre: string, etape: string }

export const ORGANISME = 'DREAL Occitanie'

export const MODELES = [
  {
    id: 'dossier',
    nom: 'Refus après étude du dossier',
    objet: 'Votre candidature au poste « {offre} »',
    corps: 'Bonjour {prenom} {nom},\n\nNous vous remercions de l\'intérêt que vous portez à notre service et du temps consacré à votre candidature au poste « {offre} ».\n\nAprès une étude attentive de votre dossier, nous avons le regret de vous informer que nous ne pouvons pas y donner une suite favorable.\n\nNous vous souhaitons pleine réussite dans vos recherches.\n\nLe service des ressources humaines',
  },
  {
    id: 'entretien',
    nom: 'Refus après entretien',
    objet: 'Suite à notre entretien, poste « {offre} »',
    corps: 'Bonjour {prenom} {nom},\n\nNous vous remercions pour l\'entretien que vous nous avez accordé pour le poste « {offre} ».\n\nAprès réflexion, nous avons retenu une autre candidature, dont le profil correspond davantage aux besoins du service.\n\nNous vous souhaitons pleine réussite dans la suite de votre parcours.\n\nLe service des ressources humaines',
  },
  {
    id: 'pourvu',
    nom: 'Poste pourvu',
    objet: 'Le poste « {offre} » est pourvu',
    corps: 'Bonjour {prenom} {nom},\n\nNous vous informons que le poste « {offre} » a été pourvu.\n\nNous vous remercions de votre candidature et vous invitons à consulter nos autres offres sur Choisir le service public.\n\nLe service des ressources humaines',
  },
]

export function remplir(texte: string, d: Destinataire): string {
  return texte.replaceAll('{prenom}', d.prenom).replaceAll('{nom}', d.nom).replaceAll('{offre}', d.offre)
}

export function modeleConseille(destinataires: Destinataire[]): string {
  return destinataires.every(d => d.etape === 'Entretien') ? 'entretien' : 'dossier'
}
