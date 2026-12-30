import { reactive } from 'vue'
import { offrePrincipale } from './candidatMock'

// Données du suivi repris des maquettes Figma « Espace candidat ». Les intitulés et les compteurs
// sont ceux des maquettes ; les cartes que les maquettes comptent sans les montrer (une envoyée,
// trois archivées) viennent de espaceMock.ts.

// « Maintenant » figé pour que « aujourd'hui » et « hier » ne bougent pas d'un jour à l'autre.
export const MAINTENANT_SUIVI = new Date(2026, 11, 17, 10, 30)

const d = (mois: number, jour: number, heure = 9, minute = 0) => new Date(2026, mois - 1, jour, heure, minute)

export const CANDIDAT = 'Jean Dapel'

export type StatutSuivi
  = | 'sauvegardee'
    | 'envoyee'
    | 'en_cours_examen'
    | 'proposition'
    | 'non_retenue'
    | 'offre_close'
    | 'retiree'

export interface Message {
  id: string
  auteur: string
  // Rôle affiché à côté du nom ; « Candidat » pour les messages envoyés par le candidat.
  role: string
  envoyeLe: Date
  texte: string
  pieces?: string[]
}

export interface Conversation {
  id: string
  titre: string
  creeePar: string
  creeeLe: Date
  nonLue: boolean
  messages: Message[]
}

export interface Piece {
  nom: string
  taille: string
}

export interface Opportunite {
  id: string
  intitule: string
  organisme: string
  statut: StatutSuivi
  conversations: Conversation[]
  deposeeLe?: Date
  pieces?: Piece[]
  // Le candidat peut ouvrir lui-même une conversation seulement une fois à l'étape d'entretien
  // (décision d'Alice, 18/12/2026). Il ne voit pas cette étape : seul le bouton apparaît.
  entretien?: boolean
  // Candidature faite hors de la plateforme (retour de Marion, 30/12/2026) : par mail ou sur le site
  // du recruteur, depuis le bouton « Postuler » de l'offre. Pas de suivi d'étape, de documents ni de
  // messages : seule l'offre reste consultable. `contactExterne` : adresse mail ou nom du site.
  canal?: 'mail' | 'site'
  contactExterne?: string
  // Offre : date de sauvegarde. Candidature : dernière activité au sens de la spec (dépôt, changement
  // de statut, message reçu ou envoyé, retrait).
  derniereActivite: Date
}

export type CategorieId = 'toutes' | 'sauvegardees' | 'envoyees' | 'en_cours_examen' | 'proposition' | 'archivees'

export interface Categorie {
  id: CategorieId
  label: string
  statuts: StatutSuivi[]
}

export const categories: Categorie[] = [
  { id: 'toutes', label: 'Toutes', statuts: ['sauvegardee', 'envoyee', 'en_cours_examen', 'proposition'] },
  { id: 'sauvegardees', label: 'Sauvegardées', statuts: ['sauvegardee'] },
  { id: 'envoyees', label: 'Envoyées', statuts: ['envoyee'] },
  { id: 'en_cours_examen', label: 'En cours d’examen', statuts: ['en_cours_examen'] },
  { id: 'proposition', label: 'Proposition d’embauche', statuts: ['proposition'] },
  { id: 'archivees', label: 'Archivées', statuts: ['non_retenue', 'offre_close', 'retiree'] },
]

export const statutSuiviMeta: Record<
  Exclude<StatutSuivi, 'sauvegardee'>,
  { label: string, ton?: 'info' | 'success' | 'error' }
> = {
  envoyee: { label: 'Envoyée' },
  en_cours_examen: { label: 'En cours d’examen', ton: 'info' },
  proposition: { label: 'Proposition d’embauche', ton: 'success' },
  non_retenue: { label: 'Non retenue', ton: 'error' },
  offre_close: { label: 'Offre close' },
  retiree: { label: 'Retirée' },
}

const opportunitesDepart: Opportunite[] = [
  {
    id: 'animation',
    intitule: 'Chef de projet animation',
    organisme: 'Université de Bordeaux',
    statut: 'sauvegardee',
    conversations: [],
    derniereActivite: d(12, 17),
  },
  {
    id: 'instructeur-gironde',
    intitule: 'Instructeur administratif',
    organisme: 'Préfecture de la Gironde',
    statut: 'en_cours_examen',
    deposeeLe: d(11, 28),
    entretien: true,
    pieces: [{ nom: 'CV', taille: '1,1 Mo' }, { nom: 'Lettre de motivation', taille: '0,4 Mo' }],
    conversations: [
      {
        id: 'entretien',
        titre: 'Organisation de l’entretien',
        creeePar: 'Jean-Marc Chateau',
        creeeLe: d(12, 12, 10, 21),
        nonLue: true,
        messages: [
          {
            id: 'e1',
            auteur: 'Jean-Marc Chateau',
            role: 'Responsable',
            envoyeLe: d(12, 12, 10, 21),
            texte: 'Bonjour Jean,\n\nNous souhaitons organiser un entretien afin d’échanger avec vous au sujet du poste d’instructeur administratif.\n\nNous vous proposons les créneaux suivants :\n- Mardi 5 janvier à 9h30\n- Mardi 5 janvier à 14h00\n- Mercredi 6 janvier à 10h30\n\nMerci de nous indiquer le créneau qui vous convient le mieux.\nÀ bientôt,\nJean-Marc Chateau',
          },
          {
            id: 'e2',
            auteur: CANDIDAT,
            role: 'Candidat',
            envoyeLe: d(12, 15, 14, 21),
            texte: 'Bonjour,\nMerci pour votre message.\nLe créneau du mardi 5 janvier à 14h00 me convient parfaitement.\nBien cordialement,\nJean Dapel',
          },
          {
            id: 'e3',
            auteur: 'Jean-Marc Chateau',
            role: 'Responsable',
            envoyeLe: d(12, 16, 9, 5),
            texte: 'Bonjour,\nTrès bien, je vous envoie une invitation.\nBien cordialement,\nJean-Marc Chateau',
          },
        ],
      },
      {
        id: 'pieces',
        titre: 'Pièce complémentaire',
        creeePar: 'Claire Morel',
        creeeLe: d(12, 2, 11, 0),
        nonLue: false,
        messages: [
          {
            id: 'p1',
            auteur: 'Claire Morel',
            role: 'Gestionnaire RH',
            envoyeLe: d(12, 2, 11, 0),
            texte: 'Bonjour,\nPourriez-vous nous transmettre votre dernier arrêté de nomination ?\nMerci,\nClaire Morel',
          },
          {
            id: 'p2',
            auteur: CANDIDAT,
            role: 'Candidat',
            envoyeLe: d(12, 3, 18, 40),
            texte: 'Bonjour,\nVoici le document demandé.\nJean Dapel',
            pieces: ['Arrêté de nomination.pdf'],
          },
        ],
      },
    ],
    derniereActivite: d(12, 16),
  },
  {
    id: 'instructeur-bordeaux',
    intitule: 'Instructeur administratif',
    organisme: 'Université de Bordeaux',
    statut: 'en_cours_examen',
    deposeeLe: d(12, 12),
    pieces: [{ nom: 'CV', taille: '1,1 Mo' }, { nom: 'Lettre de motivation', taille: '0,4 Mo' }],
    conversations: [],
    derniereActivite: d(12, 12),
  },
  {
    id: 'chef-projet-si',
    intitule: 'Chef de projet SI',
    organisme: 'Direction interministérielle du numérique',
    statut: 'en_cours_examen',
    deposeeLe: d(11, 20),
    pieces: [{ nom: 'CV', taille: '1,1 Mo' }, { nom: 'Lettre de motivation', taille: '0,4 Mo' }],
    conversations: [
      {
        id: 'disponibilite',
        titre: 'Votre disponibilité',
        creeePar: 'Sophie Laurent',
        creeeLe: d(12, 9, 16, 10),
        nonLue: true,
        messages: [
          {
            id: 'd1',
            auteur: 'Sophie Laurent',
            role: 'Responsable',
            envoyeLe: d(12, 9, 16, 10),
            texte: 'Bonjour Jean,\nÀ partir de quelle date seriez-vous disponible pour prendre ce poste ?\nBien cordialement,\nSophie Laurent',
          },
        ],
      },
    ],
    derniereActivite: d(12, 9),
  },
  {
    id: 'redacteur-juridique',
    intitule: 'Rédacteur juridique',
    organisme: 'Ministère de la Culture',
    statut: 'envoyee',
    canal: 'mail',
    contactExterne: 'recrutement.juridique@culture.example.gouv.fr',
    deposeeLe: d(12, 8),
    conversations: [],
    derniereActivite: d(12, 8),
  },
  {
    id: 'charge-etudes',
    intitule: 'Chargé d’études statistiques',
    organisme: 'Ville de Lyon',
    statut: 'envoyee',
    canal: 'site',
    contactExterne: 'le site emploi de la Ville de Lyon',
    deposeeLe: d(12, 5),
    conversations: [],
    derniereActivite: d(12, 5),
  },
  {
    id: 'rh',
    intitule: 'Responsable ressources humaines',
    organisme: 'Conseil départemental du Rhône',
    statut: 'envoyee',
    deposeeLe: d(12, 2),
    pieces: [{ nom: 'CV', taille: '1,1 Mo' }, { nom: 'Lettre de motivation', taille: '0,4 Mo' }],
    conversations: [],
    derniereActivite: d(12, 2),
  },
  {
    id: 'paie',
    intitule: 'Gestionnaire de paie',
    organisme: 'Centre hospitalier de Valence',
    statut: 'non_retenue',
    deposeeLe: d(10, 15),
    pieces: [{ nom: 'CV', taille: '1,1 Mo' }, { nom: 'Lettre de motivation', taille: '0,4 Mo' }],
    conversations: [
      {
        id: 'suite',
        titre: 'Suite donnée à votre candidature',
        creeePar: 'Marc Petit',
        creeeLe: d(11, 28, 10, 0),
        nonLue: false,
        messages: [
          {
            id: 's1',
            auteur: 'Marc Petit',
            role: 'Responsable',
            envoyeLe: d(11, 28, 10, 0),
            texte: 'Bonjour,\nNous avons retenu une autre candidature pour ce poste. Merci de l’intérêt porté à notre établissement.\nMarc Petit',
          },
        ],
      },
    ],
    derniereActivite: d(11, 28),
  },
  {
    id: 'communication',
    intitule: 'Chargé de communication',
    organisme: 'Ville de Nantes',
    statut: 'offre_close',
    deposeeLe: d(10, 2),
    pieces: [{ nom: 'CV', taille: '1,1 Mo' }, { nom: 'Lettre de motivation', taille: '0,4 Mo' }],
    conversations: [],
    derniereActivite: d(11, 20),
  },
  {
    id: 'analyste',
    intitule: 'Analyste données',
    organisme: 'Insee',
    statut: 'retiree',
    deposeeLe: d(10, 20),
    pieces: [{ nom: 'CV', taille: '1,1 Mo' }, { nom: 'Lettre de motivation', taille: '0,4 Mo' }],
    conversations: [],
    derniereActivite: d(11, 5),
  },
]

// Données modifiées pendant la démo (conversations lues, messages envoyés), remises à zéro à
// chaque ouverture d'un écran.
export const opportunites = reactive<Opportunite[]>([])

export function reinitialiserSuivi() {
  opportunites.splice(0, opportunites.length, ...structuredClone(opportunitesDepart))
}

// Candidature envoyée depuis le proto complet (Postuler sur l'offre) : elle apparaît dans le suivi,
// envoyée « aujourd'hui », en tête de liste (demande d'Alice, 19/12/2026).
export function ajouterCandidatureEnvoyee(pieces: Piece[]) {
  const existante = opportunites.findIndex(o => o.id === offrePrincipale.id)
  if (existante !== -1) {
    opportunites.splice(existante, 1)
  }
  opportunites.unshift({
    id: offrePrincipale.id,
    intitule: offrePrincipale.intitule,
    organisme: offrePrincipale.organisme,
    statut: 'envoyee',
    deposeeLe: MAINTENANT_SUIVI,
    pieces,
    conversations: [],
    derniereActivite: MAINTENANT_SUIVI,
  })
}

// Badge d'une candidature : son statut, ou le canal quand elle a été faite hors de la plateforme.
export function badgeCandidature(o: Opportunite & { statut: Exclude<StatutSuivi, 'sauvegardee'> }) {
  if (o.canal === 'mail') {
    return { label: 'Envoyée par mail', ton: undefined }
  }
  if (o.canal === 'site') {
    return { label: 'Sur un site externe', ton: undefined }
  }
  return statutSuiviMeta[o.statut]
}

export function nbNonLues(o: Opportunite) {
  return o.conversations.filter(c => c.nonLue).length
}

const ETAPES = ['Envoyée', 'En cours d’examen', 'Finalisée']

export function etatCandidature(statut: Exclude<StatutSuivi, 'sauvegardee'>) {
  const titres: Record<typeof statut, string> = {
    envoyee: 'Candidature envoyée',
    en_cours_examen: 'Candidature en cours d’examen',
    proposition: 'Proposition d’embauche',
    non_retenue: 'Candidature non retenue',
    offre_close: 'Offre close',
    retiree: 'Candidature retirée',
  }
  const etape = statut === 'envoyee' ? 0 : statut === 'en_cours_examen' ? 1 : 2
  return { titre: titres[statut], etapes: ETAPES, etape }
}

export interface Envoi {
  objet: string
  texte: string
  pieces: string[]
}

let compteur = 0

// Un message envoyé compte comme dernière activité (spec « espace candidat »).
export function repondre(o: Opportunite, conversation: Conversation, envoi: Envoi) {
  conversation.messages.push({
    id: `envoi-${++compteur}`,
    auteur: CANDIDAT,
    role: 'Candidat',
    envoyeLe: new Date(MAINTENANT_SUIVI),
    texte: envoi.texte,
    pieces: envoi.pieces,
  })
  o.derniereActivite = new Date(MAINTENANT_SUIVI)
}

export function ouvrirConversation(o: Opportunite, envoi: Envoi): Conversation {
  const conversation: Conversation = {
    id: `conversation-${++compteur}`,
    titre: envoi.objet,
    creeePar: CANDIDAT,
    creeeLe: new Date(MAINTENANT_SUIVI),
    nonLue: false,
    messages: [],
  }
  o.conversations.unshift(conversation)
  repondre(o, o.conversations[0]!, envoi)
  return o.conversations[0]!
}

// Page en onglets (projection « comme l'ATS », 19/12/2026) : contenu de l'offre et documents.

// Contenu repris de l'aperçu candidat du proto création d'offre (`ApercuCandidat.vue` de
// proto/creation-offre) : présentation, missions, profil et compétences, conditions.
export interface DetailOffre {
  lieu: string
  dateLimite: string
  presentation: string
  missions: string[]
  profil: string
  criteres: string
  competences: { nom: string, niveau: string }[]
  conditions: string[]
  lien: string
}

const villes: Record<string, string> = {
  'Préfecture de la Gironde': 'Bordeaux (33)',
  'Université de Bordeaux': 'Talence (33)',
}

// Contenu générique : seule la structure de l'offre importe pour la projection.
export function detailOffre(o: Opportunite): DetailOffre {
  // L'offre du proto complet garde le contenu de sa page offre.
  if (o.id === offrePrincipale.id) {
    return {
      ...detailGenerique(o),
      lieu: offrePrincipale.localisation,
      dateLimite: offrePrincipale.dateLimiteCandidature,
      presentation: offrePrincipale.description,
      missions: offrePrincipale.missions,
      profil: offrePrincipale.profilRecherche.join(' · '),
    }
  }
  return detailGenerique(o)
}

function detailGenerique(o: Opportunite): DetailOffre {
  return {
    lieu: villes[o.organisme] ?? 'Paris (75)',
    dateLimite: '15 décembre 2026',
    presentation: `Au sein de ${o.organisme}, vous rejoignez une équipe de six agents chargée d’instruire les demandes des usagers et de les accompagner tout au long de leurs démarches.`,
    missions: [
      'Instruire les dossiers dans le respect des délais et de la réglementation',
      'Accueillir et renseigner les usagers par téléphone et par courriel',
      'Rédiger les courriers et les actes administratifs',
      'Participer à l’amélioration des procédures du service',
    ],
    profil: 'Vous appréciez le travail en équipe et le contact avec les usagers. Rigoureux et organisé, vous savez prioriser vos dossiers.',
    criteres: 'Première expérience souhaitée · Bac · Pas de diplôme d’État requis',
    competences: [
      { nom: 'Connaissance de l’environnement administratif', niveau: 'maîtrise' },
      { nom: 'Rédaction administrative', niveau: 'pratique' },
      { nom: 'Sens du service public', niveau: 'maîtrise' },
    ],
    conditions: [
      'Poste de catégorie B ouvert aux fonctionnaires et contractuels · temps complet',
      'Date de prise de poste : à partir du 1er février 2027',
      'Télétravail : oui',
      'Rémunération des fonctionnaires : selon grille indiciaire',
      'Rémunération des contractuels : selon expérience (CDD de 3 ans)',
    ],
    lien: 'https://choisirleservicepublic.gouv.fr/',
  }
}

export interface DocumentEnvoye {
  nom: string
  conversation: Conversation
  message: Message
}

// Pièces jointes envoyées par le candidat dans ses messages, de la plus récente à la plus ancienne.
export function documentsEnvoyes(o: Opportunite): DocumentEnvoye[] {
  return o.conversations
    .flatMap(conversation => conversation.messages
      .filter(message => message.auteur === CANDIDAT)
      .flatMap(message => (message.pieces ?? []).map(nom => ({ nom, conversation, message }))))
    .sort((a, b) => b.message.envoyeLe.getTime() - a.message.envoyeLe.getTime())
}

export function remplacerPiece(document: DocumentEnvoye, nouveauNom: string) {
  const pieces = document.message.pieces ?? []
  pieces.splice(pieces.indexOf(document.nom), 1, nouveauNom)
}

export function supprimerPiece(document: DocumentEnvoye) {
  const pieces = document.message.pieces ?? []
  pieces.splice(pieces.indexOf(document.nom), 1)
}
