// Modèle et données du proto « Offres avec autorisation », copié du proto « Offres sans autorisation » (11/12/2026).
// Organisme avec un circuit d'autorisation (doc PO « Création manuelle des offres », section 4) : brouillon → en attente
// d'autorisation → autorisée → publiée → dépubliée. Correction demandée : retour en brouillon ; refus : état final.
// Trois objets : la fiche de poste (référentiel), l'offre (informations internes, annonce, publication)
// et son formulaire de candidature. Tout est local et fictif ; conservé pendant la session (sessionStorage).

import { reactive } from 'vue'
import logoFranceTravail from '../../assets/logo-france-travail.webp'
import logoLinkedin from '../../assets/logo-linkedin.webp'

export type OrigineFiche = 'ats' | 'sirh' | 'document'
export interface LieuPoste {
  adresse: string
  ville: string
  /** Coordonnées, renseignées quand l'adresse est choisie dans les suggestions. */
  geo?: string
  affectation?: string
}

/** Statut de l'offre. La validation n'est pas un statut : elle se suit à part (voir EtatValidation). */
export type EtatOffre = 'brouillon' | 'publiee' | 'retiree' | 'archivee'
export type EtatValidation = 'non_demandee' | 'en_attente' | 'validee' | 'refusee'
export type OrigineContenu = 'fiche' | 'fichier' | 'manuel' | 'duplication' | 'televersement'
export type Piece = 'cv' | 'lm' | 'portfolio'
export type Exigence = 'non' | 'facultatif' | 'obligatoire'

export interface Evenement {
  date: string
  texte: string
  /** Qui a fait l'action (historique d'activité, revue UI du 27/11/2026). Vide : action automatique. */
  par?: string
}

export interface Fiche {
  id: string
  intitule: string
  service: string
  localisation: string
  categories: string[]
  statuts: string[]
  codePoste: string
  missions: string
  activites: string[]
  competences: string[]
  profil: string
  environnement: string
  teletravail: string
  conditions: string
  origine: OrigineFiche
  /** Fiche récupérée d'un SIRH (simulation) : référence et dernière synchronisation. */
  sirh?: { reference: string, synchroLe: string }
  /** Fiche issue d'un document ajouté (simulation). */
  document?: { nom: string, ajouteLe: string }
  statut: 'active' | 'archivee'
  modifieLe: string
  historique: Evenement[]
}

/** Une validation du circuit : un nom et un ou plusieurs valideurs ; l'accord d'un seul suffit. */
export interface GroupeValidation {
  nom: string
  valideurs: string[]
}

/** Réponse d'une validation sur une offre (circuit figé à la demande). */
export interface ValidationOffre extends GroupeValidation {
  decision: 'attente' | 'accord' | 'refus'
  par?: string
  le?: string
  commentaire?: string
  forcee?: boolean
}

export interface Membre {
  nom: string
  role: 'Responsable' | 'Recruteur' | 'Contributeur'
}

/** Un champ modifié dans une proposition : valeur actuelle, valeur proposée, et la décision du rédacteur. */
export interface ChangementChamp {
  cle: string
  libelle: string
  avant: unknown
  apres: unknown
  statut?: 'acceptee' | 'ignoree'
}

/**
 * Proposition de modification d'un valideur, préparée dans une section et envoyée avec sa décision.
 * Le valideur ne modifie jamais l'offre : la personne qui la rédige accepte ou ignore chaque champ.
 */
export interface Proposition {
  par: string
  le: string
  section: 'annonce' | 'candidature' | 'publication'
  champs: ChangementChamp[]
}

export interface Offre {
  id: string
  /** Fiche de poste rattachée ; vide si l'offre n'en a pas (formulaire vide, offre reprise sans fiche). */
  ficheId: string
  etat: EtatOffre
  origineContenu: OrigineContenu
  sourceOffreId?: string
  /** Personne qui a créé l'offre (par défaut, le compte connecté). */
  creePar?: string
  /** Service qui recrute, quand l'offre n'a pas de fiche de poste qui le précise. */
  service?: string
  /** Responsables du recrutement, une fois l'offre publiée (écran « Mes recrutements »). */
  responsables?: string[]

  // Suivi interne — jamais publié, saisi dans l'annonce (encadrés gris). Les données de contexte ne sont jamais recopiées.
  referenceInterne: string
  nbPostes: string
  dateVacance: string
  /** Poste susceptible d'être vacant : date pas encore connue (retours tests, 09/12/2026). */
  dateVacanceInconnue?: boolean
  motifRecrutement: string
  agentRemplace: string
  motifDepart: string
  codePoste: string
  groupeRifseep: string
  cycleTravail: string
  commentaireValideurs: string
  /** Services validateurs à qui s'adresse le commentaire ; vide = tous. */
  commentairePour?: string[]
  /** Saisi par l'équipe RH (valideurs) pendant la validation. */
  commentaireRH?: string
  referenceFranceTravail?: string
  ficheJointe?: string

  // 2. Annonce — ce que lit le candidat (article D311-8 du CGFP)
  titre: string
  categorie: string
  statutPoste: string
  ouvertA: string[]
  fondementJuridique: string
  metier: string
  competences: string[]
  /** Niveau attendu par compétence, de 1 à 3, facultatif (Alice, 10/12/2026). */
  niveauxCompetences?: Record<string, number>
  descriptifEmployeur: string
  presentation: string
  missions: string
  profil: string
  conditions: string
  tempsTravail: string
  /** Rémunération des fonctionnaires. */
  remuneration: string
  remunerationContractuels?: string
  teletravail: string
  lieu: string
  /** Retiré de l'annonce (paramétré dans l'ATS) ; conservé pour les anciennes données. */
  contact: string
  versant?: string
  natureContrat?: string
  niveauExperience?: string
  niveauEtudes?: string
  langues?: string
  management?: string
  corps?: string
  grade?: string
  /** Plusieurs corps et grades possibles, choisis dans une liste fixe (retour PO, 26/11/2026). `corps` et `grade` en sont le texte. */
  corpsListe?: string[]
  gradesListe?: string[]
  /** Famille du RMFP+, choisie avant le métier. */
  famille?: string
  infosComplementaires?: string
  /** Lien URL vers l'avis de vacance au Journal officiel. */
  lienJO?: string
  diplomeEtat?: string
  specialisation?: string
  /** Langues demandées, chacune avec son niveau (obligatoire si une langue est ajoutée). */
  languesListe?: { langue: string, niveau: string }[]
  /** Poste itinérant : `lieu` contient alors le département de l'organisme, à la place des villes. */
  sansLieuFixe?: boolean
  /** Lieux du poste (retour PO, F9) : chacun avec son adresse, choisie dans une liste (saisie assistée) et géolocalisée. */
  lieux?: LieuPoste[]
  /** Adresse du service recruteur, distincte des lieux d'exercice du poste (ordre « en entonnoir », Alice, 10/12/2026). */
  adresseService?: LieuPoste
  /** Géolocalisation : adresse du poste (ancien champ unique, gardé pour la compatibilité). */
  adresse?: string
  /** Lieu d'affectation (sans géolocalisation). */
  lieuAffectation?: string

  // 3. Formulaire de candidature
  modeCandidature: 'ats' | 'courriel' | 'externe'
  courrielCandidature: string
  urlCandidature: string
  pieces: Record<Piece, Exigence>
  questions: string[]
  /** Questions RQTH et fonctionnaire (oui / non) : posées par défaut, le recruteur peut les masquer (retour PO, 26/11/2026). */
  questionsFixes?: Partial<Record<'rqth' | 'fonctionnaire', boolean>>

  // 4. Processus et 5. Équipe
  processusPersonnalise: boolean
  etapesProcessus: string[]
  equipe: Membre[]

  // 6. Publication : une seule date de fin, qui est aussi la date limite de candidature
  dateDebut: string
  dateFin: string
  urgence: boolean
  diffusion?: 'simple' | 'multi'
  canaux: string[]
  publications: Record<string, { etat: 'publiee' | 'arretee', debut: string, fin: string }>

  // Validation (ancienne DAR)
  validationEtat: EtatValidation
  validations?: ValidationOffre[]
  validationDemandeeLe?: string
  validationDemandeePar?: string
  validationObtenueLe?: string
  modifieeDepuisValidation?: boolean
  propositions?: Proposition[]
  /** « Correction demandée » par un valideur : l'offre est revenue en brouillon avec ce commentaire (doc PO, section 4). */
  /**
   * Correction demandée par un valideur. `champs` : champs du socle visés (clés de SOCLE), avec leur valeur au moment de
   * la demande ; un champ reste « à corriger » (en erreur) tant que sa valeur n'a pas changé (Alice, 11/12/2026).
   * `commentaires` : ce qu'il faut corriger, champ par champ (Alice, 16/12/2026) ; `commentaire` : message général.
   */
  correction?: { nom: string, par: string, le: string, commentaire: string, champs?: Record<string, string>, commentaires?: Record<string, string> }
  /** Valeurs du socle au moment de l'autorisation : en modifier une annule l'autorisation (doc PO, section 4). */
  socleAutorise?: Record<string, string>

  notifications: 'chaque' | 'cinq' | 'quotidien' | 'aucune'
  /** Candidatures pas encore ouvertes (fictif, pour la colonne « Action à faire »). */
  nouvellesCandidatures?: number
  creeLe: string
  modifieLe: string
  publieeLe?: string
  retireeLe?: string
  archiveeLe?: string
  historique: Evenement[]
  /** Recrutement clos (Alice, 04/12/2026, ticket 2455) : date de clôture. Absent : recrutement en cours. */
  recrutementClos?: { le: string, offreArchivee?: boolean }
}

/** Le socle : les champs sur lesquels porte la décision des valideurs. Les modifier annule une autorisation. */
export const SOCLE: { cle: keyof Offre, label: string }[] = [
  { cle: 'titre', label: 'Intitulé de l\'offre' },
  { cle: 'categorie', label: 'Catégorie' },
  { cle: 'metier', label: 'Métier' },
  { cle: 'statutPoste', label: 'Statut du poste' },
  { cle: 'dateVacance', label: 'Date de vacance' },
  { cle: 'nbPostes', label: 'Nombre de postes' },
  { cle: 'motifRecrutement', label: 'Motif de recrutement' },
]
export const AUTHORIZATION_FIELDS = SOCLE

export const LIBELLES_ETAT: Record<EtatOffre, string> = {
  brouillon: 'En préparation',
  publiee: 'Publiée',
  retiree: 'Retirée',
  archivee: 'Archivée',
}

export const LIBELLES_VALIDATION: Record<EtatValidation, string> = {
  non_demandee: 'Non demandée',
  en_attente: 'En attente d\'autorisation',
  validee: 'Autorisée',
  refusee: 'Refusée',
}

export const LIBELLES_ORIGINE: Record<OrigineFiche, string> = {
  ats: 'Créée dans l\'ATS',
  sirh: 'Récupérée du SIRH',
  document: 'Issue d\'un document',
}

export const LIBELLES_CONTENU: Record<OrigineContenu, string> = {
  fiche: 'Depuis la fiche de poste',
  fichier: 'Depuis un fichier',
  manuel: 'Formulaire vide',
  duplication: 'Duplication d\'une offre',
  televersement: 'Offre téléversée',
}

export const PIECES: { id: Piece, label: string }[] = [
  { id: 'cv', label: 'CV' },
  { id: 'lm', label: 'Lettre de motivation' },
  { id: 'portfolio', label: 'Portfolio' },
]

// A+ ajoutée (retours tests, 09/12/2026).
export const CATEGORIES = ['A+', 'A', 'B', 'C']
export const STATUTS_POSTE = ['Création de poste', 'Poste vacant', 'Poste susceptible d\'être vacant']
/** La date de vacance ne concerne qu'un poste vacant ou susceptible de l'être, pas une création (Alice, 10/12/2026). */
export function avecDateVacance(o: Pick<Offre, 'statutPoste'>): boolean {
  return o.statutPoste === 'Poste vacant' || o.statutPoste === 'Poste susceptible d\'être vacant'
}
export const MOTIFS_RECRUTEMENT = ['Création de poste', 'Remplacement', 'Renouvellement', 'Vacance de poste']
export const MOTIFS_DEPART = ['Mutation', 'Départ à la retraite', 'Fin de contrat', 'Disponibilité', 'Démission']
// Quotité du poste, distincte du temps partiel que l'agent peut demander ensuite (retours tests, 09/12/2026 ;
// vocabulaire à valider par un expert RH). « Temps incomplet » retiré : il se confondait avec « non complet ».
/** Télétravail en Oui / Non (Alice, 10/12/2026) ; les anciennes valeurs détaillées sont lues comme Oui ou Non. */
export function teletravailOuiNon(v?: string): '' | 'Oui' | 'Non' {
  return !v ? '' : ['Non', 'Pas de télétravail'].includes(v) ? 'Non' : 'Oui'
}
export const TEMPS_TRAVAIL = [
  { value: 'complet', label: 'Temps complet' },
  { value: 'non_complet', label: 'Temps non complet (moins de 35 heures par semaine)' },
]
/** Limites de caractères des champs texte (retours tests, 09/12/2026 ; valeurs à confirmer avec Choisir le Service Public). */
/** Niveaux attendus d'une compétence (Alice, 10/12/2026 ; libellés à valider). */
export const NIVEAUX_COMPETENCE = [
  { value: 1, label: 'Notions' },
  { value: 2, label: 'Maîtrise' },
  { value: 3, label: 'Expertise' },
]
export const niveauCompetence = (n?: number) => NIVEAUX_COMPETENCE.find(x => x.value === n)?.label

export const LIMITES = { titre: 150, missions: 4000, profil: 2000, descriptifEmployeur: 1000, presentation: 2000, conditions: 1000, remuneration: 100, infosComplementaires: 1000 } as const
/** Intitulé tel que publié : « (F/H) » ajouté automatiquement, comme sur Choisir le Service Public (retours tests, 09/12/2026). */
export function titreAffiche(titre: string): string {
  const t = titre.replace(/\s*\(?\b[FH]\s*\/\s*[FH]\)?\s*$/i, '').trim()
  return t ? `${t} (F/H)` : ''
}
export function plusMois(date: string, n: number): string {
  const d = new Date(`${date}T12:00:00`)
  d.setMonth(d.getMonth() + n)
  return iso(d)
}

/** Extrait fictif du référentiel RMFP+ : le métier choisi propose ses compétences, déjà cochées. */
export const METIERS = [
  { id: 'gest-paie', libelle: 'Gestionnaire paie', domaine: 'Ressources humaines', competences: ['Réglementation statutaire et indemnitaire', 'Maîtrise des outils de paie', 'Contrôle des éléments variables', 'Rigueur et confidentialité'] },
  { id: 'charge-recrut', libelle: 'Chargé·e de recrutement', domaine: 'Ressources humaines', competences: ['Techniques de recrutement', 'Statut de la fonction publique', 'Conduite d\'entretien', 'Sens de la relation'] },
  { id: 'cp-si', libelle: 'Chef·fe de projet maîtrise d\'ouvrage SI', domaine: 'Numérique et systèmes d\'information', competences: ['Gestion de projet', 'Expression de besoins', 'Pilotage de prestataires', 'Conduite du changement', 'Architecture des SI', 'Réglementation des données personnelles'] },
  { id: 'assist-admin', libelle: 'Assistant·e administratif·ve', domaine: 'Administration générale', competences: ['Outils bureautiques', 'Organisation', 'Accueil du public', 'Rédaction de courriers'] },
  { id: 'accueil', libelle: 'Chargé·e d\'accueil', domaine: 'Administration générale', competences: ['Accueil physique et téléphonique', 'Orientation du public', 'Gestion des situations difficiles'] },
  { id: 'resp-si', libelle: 'Responsable des systèmes d\'information', domaine: 'Numérique et systèmes d\'information', competences: ['Management d\'équipe', 'Architecture des SI', 'Sécurité des SI', 'Pilotage budgétaire'] },
  // Métiers ajoutés pour éprouver la recherche (retour PO, 01/12/2026 : « il risque d'y avoir beaucoup de métiers »).
  { id: 'gest-rh', libelle: 'Gestionnaire ressources humaines', domaine: 'Ressources humaines', competences: ['Statut de la fonction publique', 'Gestion administrative des carrières', 'Outils SIRH', 'Sens de la relation'] },
  { id: 'cons-carriere', libelle: 'Conseiller·ère mobilité carrière', domaine: 'Ressources humaines', competences: ['Accompagnement individuel', 'Statut de la fonction publique', 'Conduite d\'entretien'] },
  { id: 'formation', libelle: 'Chargé·e de formation', domaine: 'Ressources humaines', competences: ['Ingénierie de formation', 'Gestion budgétaire', 'Animation de groupe'] },
  { id: 'dev', libelle: 'Développeur·se', domaine: 'Numérique et systèmes d\'information', competences: ['Langages de programmation', 'Tests et qualité logicielle', 'Travail en équipe'] },
  { id: 'admin-sys', libelle: 'Administrateur·rice systèmes et réseaux', domaine: 'Numérique et systèmes d\'information', competences: ['Architecture des SI', 'Sécurité des SI', 'Supervision des infrastructures'] },
  { id: 'data', libelle: 'Data scientist', domaine: 'Numérique et systèmes d\'information', competences: ['Analyse de données', 'Statistiques', 'Langages de programmation'] },
  { id: 'secretaire', libelle: 'Secrétaire de direction', domaine: 'Administration générale', competences: ['Outils bureautiques', 'Organisation', 'Rédaction de courriers', 'Rigueur et confidentialité'] },
  { id: 'courrier', libelle: 'Gestionnaire du courrier', domaine: 'Administration générale', competences: ['Organisation', 'Outils bureautiques'] },
  { id: 'juriste', libelle: 'Juriste', domaine: 'Affaires juridiques', competences: ['Droit administratif', 'Veille réglementaire', 'Analyse et synthèse', 'Communication écrite'] },
  { id: 'juriste-env', libelle: 'Juriste en droit de l\'environnement', domaine: 'Affaires juridiques', competences: ['Droit de l\'environnement', 'Droit administratif', 'Veille réglementaire'] },
  { id: 'marches', libelle: 'Acheteur·se public·que', domaine: 'Affaires juridiques', competences: ['Commande publique', 'Négociation', 'Droit administratif'] },
  { id: 'comptable', libelle: 'Gestionnaire comptable', domaine: 'Finances et budget', competences: ['Comptabilité publique', 'Contrôle des dépenses', 'Rigueur et confidentialité'] },
  { id: 'budget', libelle: 'Chargé·e du contrôle de gestion', domaine: 'Finances et budget', competences: ['Gestion budgétaire', 'Analyse de données', 'Analyse et synthèse'] },
  { id: 'biodiv', libelle: 'Chargé·e de mission biodiversité', domaine: 'Environnement et transition écologique', competences: ['Écologie et biodiversité', 'Droit de l\'environnement', 'Conduite de projet partenarial'] },
  { id: 'eau', libelle: 'Chargé·e de mission eau et milieux aquatiques', domaine: 'Environnement et transition écologique', competences: ['Hydrologie', 'Police de l\'eau', 'Conduite de projet partenarial'] },
  { id: 'inspecteur-ic', libelle: 'Inspecteur·rice des installations classées', domaine: 'Environnement et transition écologique', competences: ['Réglementation des installations classées', 'Contrôle sur site', 'Rédaction de rapports'] },
  { id: 'urbanisme', libelle: 'Instructeur·rice des autorisations d\'urbanisme', domaine: 'Aménagement et urbanisme', competences: ['Droit de l\'urbanisme', 'Lecture de plans', 'Accueil du public'] },
  { id: 'amenagement', libelle: 'Chargé·e d\'études aménagement du territoire', domaine: 'Aménagement et urbanisme', competences: ['Analyse territoriale', 'Cartographie et SIG', 'Conduite de projet partenarial'] },
  { id: 'communication', libelle: 'Chargé·e de communication', domaine: 'Communication', competences: ['Communication écrite', 'Réseaux sociaux', 'Relations presse'] },
  { id: 'graphiste', libelle: 'Graphiste', domaine: 'Communication', competences: ['Logiciels de PAO', 'Identité visuelle', 'Travail en équipe'] },
]
export const metier = (id: string) => METIERS.find(m => m.id === id)
/**
 * Familles du RMFP+ (fictif : reprend les domaines de l'extrait ci-dessus). On peut choisir la famille ou le métier en
 * premier ; un métier choisi remplit sa famille (retour PO, 01/12/2026).
 */
export const FAMILLES = [...new Set(METIERS.map(m => m.domaine))].sort((a, b) => a.localeCompare(b, 'fr'))

/** Extrait fictif de la liste des compétences du RMFP : on n'ajoute une compétence que depuis cette liste (retour PO). */
export const COMPETENCES_RMFP = [...new Set([
  ...METIERS.flatMap(m => m.competences),
  'Analyse et synthèse',
  'Communication écrite',
  'Conduite de réunion',
  'Droit administratif',
  'Gestion budgétaire',
  'Travail en équipe',
  'Veille réglementaire',
])].sort((a, b) => a.localeCompare(b, 'fr'))

/**
 * Deux niveaux de compétences dans le RMFP+ (revue UI, 27/11/2026) : savoir-faire et connaissances.
 * Classement fictif pour la démo, à remplacer par celui du référentiel.
 */
const CONNAISSANCES = new Set(['Réglementation statutaire et indemnitaire', 'Statut de la fonction publique', 'Architecture des SI', 'Sécurité des SI', 'Droit administratif', 'Gestion budgétaire', 'Droit de l\'environnement', 'Droit de l\'urbanisme', 'Comptabilité publique', 'Commande publique', 'Écologie et biodiversité', 'Hydrologie', 'Réglementation des installations classées', 'Statistiques', 'Langages de programmation', 'Réglementation des données personnelles'])
export function typeCompetence(c: string): 'Savoir-faire' | 'Connaissance' {
  return CONNAISSANCES.has(c) ? 'Connaissance' : 'Savoir-faire'
}

/**
 * Corps et grades (liste fixe, retour PO). Extrait illustratif, à remplacer par le référentiel officiel :
 * plusieurs corps et plusieurs grades peuvent être choisis, les grades proposés dépendent des corps choisis.
 */
export const CORPS: { nom: string, categorie: string, grades: string[] }[] = [
  { nom: 'Attachés d\'administration de l\'État', categorie: 'A', grades: ['Attaché', 'Attaché principal', 'Attaché hors classe'] },
  { nom: 'Ingénieurs des travaux publics de l\'État', categorie: 'A', grades: ['Ingénieur', 'Ingénieur divisionnaire', 'Ingénieur hors classe'] },
  { nom: 'Secrétaires administratifs', categorie: 'B', grades: ['Classe normale', 'Classe supérieure', 'Classe exceptionnelle'] },
  { nom: 'Techniciens supérieurs du développement durable', categorie: 'B', grades: ['Technicien', 'Technicien principal', 'Technicien en chef'] },
  { nom: 'Adjoints administratifs', categorie: 'C', grades: ['Adjoint administratif', 'Adjoint administratif principal de 2e classe', 'Adjoint administratif principal de 1re classe'] },
]

/** Langues proposées (liste fixe, retour PO). */
export const LANGUES = ['Allemand', 'Anglais', 'Arabe', 'Chinois', 'Espagnol', 'Italien', 'Langue des signes française', 'Néerlandais', 'Portugais', 'Russe']
const MOTS_METIER: [string, string][] = [['paie', 'gest-paie'], ['recrutement', 'charge-recrut'], ['projet', 'cp-si'], ['assistant', 'assist-admin'], ['accueil', 'accueil'], ['informatique', 'resp-si']]

/** Support maître : toute publication passe par lui (simple diffusion). */
export const SUPPORT_MAITRE = { id: 'csp', nom: 'Choisir le Service Public', detail: 'Support de publication maître' }
/** Sites partenaires proposés en multi-diffusion (liste indicative, simulée). */
// Modalités fictives (démo), à remplacer par celles des vrais partenaires.
// Intranet et Apec retirés pour cette version (retour PO, 01/12/2026).
// Logos fournis par Alice (01/12/2026).
export const SITES_PARTENAIRES: { id: string, nom: string, detail: string, modalite: string, delaiHeures?: number, logo?: string }[] = [
  { id: 'francetravail', nom: 'France Travail', logo: logoFranceTravail, delaiHeures: 24, detail: 'Site d\'emploi généraliste', modalite: 'Après « Publier », l\'offre apparaît sur France Travail dans les 24 heures.' },
  { id: 'linkedin', nom: 'LinkedIn', logo: logoLinkedin, detail: 'Réseau professionnel', modalite: 'La publication dépend du contrat de votre organisme avec LinkedIn.' },
]
/**
 * Sites désactivés par l'organisme (retour PO, 01/12/2026) : la ligne reste visible, mais l'agent qui crée l'offre ne
 * peut pas la cocher. Réglé par la story (pas gardé dans les données de la session).
 */
export const sitesDesactives = reactive<{ ids: string[] }>({ ids: [] })
export const siteDesactive = (id: string) => sitesDesactives.ids.includes(id)
export const CANAUX_DIFFUSION = [SUPPORT_MAITRE, ...SITES_PARTENAIRES]

/** Paramètres de l'organisme, administrés par le superviseur. */
export interface Organisme {
  nom: string
  superviseur: string
  /** « Faire valider les offres avant publication » : désactivé par défaut. */
  validationActive: boolean
  /**
   * L'organisme gère ses offres dans l'ATS (règle du ticket #2931, 30/12/2026). Si oui, ses offres téléversées par API
   * (ingestion) sont modifiables comme les autres ; sinon, elles viennent d'un autre outil (diffusion) et restent en
   * lecture seule.
   */
  utiliseAts?: boolean
  groupes: GroupeValidation[]
  etapesRecrutement: string[]
  /** Droits des agents : créer des offres, publier, autoriser (peut être désigné valideur). */
  agents: { nom: string, creer: boolean, publier: boolean, autoriser?: boolean }[]
  versant?: string
  /** Département de l'organisme, simulé (Alice, 16/12/2026) : localise les offres sans lieu fixe. Source à confirmer. */
  departement: string
  /** Marque employeur : présentation de l'organisme, rédigée par le superviseur et reprise dans les offres (Alice, 10/12/2026). */
  presentation?: string
  /** Lien vers la page employeur de l'organisme, renseigné avec la présentation (Alice, 10/12/2026). */
  pageEmployeur?: string
  journal: Evenement[]
}

export const VERSANTS = ['Fonction publique de l\'État', 'Fonction publique territoriale', 'Fonction publique hospitalière']

/** Autrice des données de démonstration, et compte connecté par défaut. */
export const UTILISATEUR = 'Camille Moreau'
/** Compte connecté, choisi par la story (Alice, 16/12/2026) : le proto se regarde comme demandeur ou comme valideur. */
export const compte = reactive({ nom: UTILISATEUR })

// --- Dates (ISO, relatives à aujourd'hui pour que la démonstration reste juste) ---

export function aujourdhui(): string {
  return iso(new Date())
}
function iso(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}
export function plusJours(date: string, n: number): string {
  const d = new Date(`${date}T12:00:00`)
  d.setDate(d.getDate() + n)
  return iso(d)
}
export function plusUnMois(date: string): string {
  const d = new Date(`${date}T12:00:00`)
  d.setMonth(d.getMonth() + 1)
  return iso(d)
}
const J = (n: number) => plusJours(aujourdhui(), n)
/** « 12 novembre 2026 » */
export function dateLongue(date: string): string {
  return date ? new Date(`${date}T12:00:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }) : ''
}
export function joursRestants(date: string): number {
  return Math.round((new Date(`${date}T12:00:00`).getTime() - new Date(`${aujourdhui()}T12:00:00`).getTime()) / 86400000)
}
/** Publiée et se termine sous 7 jours. */
export function termineBientot(o: Offre): boolean {
  return o.etat === 'publiee' && Boolean(o.dateFin) && joursRestants(o.dateFin) <= 7
}

// --- Données fictives ---

function fichesInitiales(): Fiche[] {
  const base = { statut: 'active' as const, teletravail: '', conditions: '', environnement: '', codePoste: '' }
  return [
    {
      ...base,
      id: 'FP-SG-2026-007',
      intitule: 'Gestionnaire de paie',
      service: 'Secrétariat général — Bureau des ressources humaines',
      localisation: 'Toulouse (31)',
      categories: ['B'],
      statuts: ['titulaire', 'contractuel'],
      codePoste: 'SG-PAIE',
      missions: 'Au sein du BRH, le titulaire assure la pré-liquidation de la paie des agents (tit. et contr.) relevant du périmètre de gestion (env. 900 ag.) en lien avec le CSRH et la DRFiP.',
      activites: ['Saisie et contrôle des EVS dans le SIRH', 'Calcul des IJ, rappels et précomptes', 'Réponse aux sollicitations des agents', 'Participation à la fiabilisation des données de paie'],
      competences: ['Réglementation statutaire et indemnitaire (RIFSEEP)', 'Maîtrise d\'un logiciel de paie', 'Rigueur', 'Discrétion'],
      profil: 'Agent de cat. B ou contractuel ; expérience paie souhaitée.',
      environnement: 'BRH : 12 ETP dont cellule paie 5 ETP. Pics d\'activité liés au calendrier de paie.',
      teletravail: '1 jour par semaine',
      origine: 'ats',
      modifieLe: '2 septembre 2026',
      historique: [{ date: '12 mars 2026', texte: 'Fiche créée dans l\'ATS par Camille Moreau' }, { date: '2 septembre 2026', texte: 'Fiche modifiée — compétences' }],
    },
    {
      ...base,
      id: 'FP-SIRH-48213',
      intitule: 'Chargé·e de recrutement',
      service: 'Secrétariat général — Bureau des ressources humaines',
      localisation: 'Toulouse (31)',
      categories: ['A'],
      statuts: ['titulaire', 'contractuel'],
      codePoste: 'RH-RECR-02',
      missions: 'Piloter les recrutements de la direction : définition des besoins avec les managers, rédaction et diffusion des offres, présélection, organisation des jurys.',
      activites: ['Accompagner les managers dans la définition du besoin', 'Diffuser les offres', 'Présélectionner les candidatures', 'Organiser les entretiens et jurys'],
      competences: ['Techniques de recrutement', 'Statut de la fonction publique', 'Conduite d\'entretien'],
      profil: 'Expérience en recrutement public ou privé.',
      environnement: 'Cellule recrutement de 3 personnes.',
      origine: 'sirh',
      sirh: { reference: 'SIRH-RH-48213', synchroLe: '20 octobre 2026' },
      modifieLe: '20 octobre 2026',
      historique: [{ date: '4 février 2025', texte: 'Fiche récupérée du SIRH ministériel (simulation)' }, { date: '20 octobre 2026', texte: 'Synchronisation SIRH — aucun changement' }],
    },
    {
      ...base,
      id: 'FP-SG-2026-011',
      intitule: 'Juriste marchés publics',
      service: 'Secrétariat général — Pôle juridique',
      localisation: 'Toulouse (31)',
      categories: ['A'],
      statuts: ['titulaire', 'contractuel'],
      codePoste: 'SG-JUR-03',
      missions: 'Sécuriser la commande publique de la direction : conseil aux services, rédaction des pièces de marché, suivi des procédures et des précontentieux.',
      activites: ['Conseiller les services acheteurs', 'Rédiger les pièces administratives des marchés', 'Analyser les offres avec les services', 'Suivre les précontentieux'],
      competences: ['Droit de la commande publique', 'Rédaction juridique', 'Analyse des offres'],
      profil: 'Juriste de formation, expérience en commande publique appréciée.',
      environnement: 'Pôle juridique de 4 personnes.',
      origine: 'ats',
      modifieLe: '5 novembre 2026',
      historique: [{ date: '5 novembre 2026', texte: 'Fiche créée dans l\'ATS par Julien Lefèvre' }],
    },
    {
      ...base,
      id: 'FP-DOC-2026-002',
      intitule: 'Chef·fe de projet numérique',
      service: 'Secrétariat général — Pôle numérique',
      localisation: 'Montpellier (34)',
      categories: ['A'],
      statuts: ['titulaire', 'contractuel'],
      codePoste: 'NUM-CPN',
      missions: 'Conduire les projets de dématérialisation des démarches de la direction, de l\'expression du besoin à la mise en service, en lien avec les métiers et les prestataires.',
      activites: ['Recueillir les besoins des services', 'Piloter les prestataires', 'Accompagner les utilisateurs'],
      competences: ['Gestion de projet agile', 'Connaissance des démarches en ligne', 'Animation de réunions'],
      profil: '',
      teletravail: '2 jours par semaine',
      origine: 'document',
      document: { nom: 'fiche_poste_CPN_v3.docx', ajouteLe: '14 octobre 2026' },
      modifieLe: '14 octobre 2026',
      historique: [{ date: '14 octobre 2026', texte: 'Fiche constituée à partir du document fiche_poste_CPN_v3.docx (extraction simulée)' }],
    },
    {
      ...base,
      id: 'FP-SG-2025-031',
      intitule: 'Assistant·e administratif·ve',
      service: 'Service Aménagement',
      localisation: 'Toulouse (31)',
      categories: ['C'],
      statuts: ['titulaire', 'contractuel'],
      codePoste: 'SA-ASSIST',
      missions: 'Assurer l\'accueil et le secrétariat du service : courrier, agendas, préparation des dossiers et des réunions.',
      activites: ['Gérer le courrier et les agendas', 'Préparer les réunions', 'Accueillir le public'],
      competences: ['Outils bureautiques', 'Organisation', 'Sens de l\'accueil'],
      profil: 'Expérience en secrétariat appréciée.',
      origine: 'ats',
      modifieLe: '3 juin 2025',
      historique: [{ date: '3 juin 2025', texte: 'Fiche créée dans l\'ATS par Nadia Benali' }],
    },
    {
      ...base,
      id: 'FP-SG-2024-031',
      intitule: 'Responsable informatique',
      service: 'Secrétariat général — Pôle numérique',
      localisation: 'Toulouse (31)',
      categories: ['A'],
      statuts: ['titulaire', 'contractuel'],
      codePoste: 'NUM-RESP',
      missions: 'Encadrer le pôle numérique (6 agents) et garantir le bon fonctionnement du système d\'information de la direction.',
      activites: ['Encadrer le pôle', 'Piloter le budget informatique', 'Assurer la sécurité du système d\'information'],
      competences: ['Management', 'Architecture des systèmes d\'information', 'Sécurité informatique'],
      profil: '',
      origine: 'sirh',
      sirh: { reference: 'SIRH-NUM-30117', synchroLe: '20 octobre 2026' },
      modifieLe: '3 avril 2026',
      historique: [{ date: '3 avril 2026', texte: 'Fiche récupérée du SIRH ministériel (simulation)' }],
    },
    {
      ...base,
      id: 'FP-SG-2023-010',
      intitule: 'Chargé·e d\'accueil',
      service: 'Secrétariat général',
      localisation: 'Toulouse (31)',
      categories: ['C'],
      statuts: ['titulaire'],
      codePoste: 'SG-ACC',
      missions: 'Accueillir et orienter les visiteurs et les appels.',
      activites: [],
      competences: ['Sens de l\'accueil'],
      profil: '',
      origine: 'ats',
      statut: 'archivee',
      modifieLe: '10 janvier 2026',
      historique: [{ date: '2 mai 2023', texte: 'Fiche créée dans l\'ATS' }, { date: '10 janvier 2026', texte: 'Fiche archivée (accueil mutualisé)' }],
    },
  ]
}

const ETAPES_RECRUTEMENT = ['Candidature reçue', 'Présélection', 'Entretien', 'Proposition', 'Recrutement']

/** Champs de contexte : propres à un recrutement, jamais recopiés (ni depuis une fiche, ni en dupliquant). */
function contexteVide() {
  return {
    referenceInterne: '',
    nbPostes: '1',
    dateVacance: '',
    motifRecrutement: '',
    agentRemplace: '',
    motifDepart: '',
    codePoste: '',
    groupeRifseep: '',
    cycleTravail: '',
    commentaireValideurs: '',
    ficheJointe: undefined as string | undefined,
    dateDebut: '',
    dateFin: '',
    urgence: false,
  }
}

function socle() {
  return {
    ...contexteVide(),
    ouvertA: ['titulaire', 'contractuel'],
    fondementJuridique: '',
    descriptifEmployeur: 'La DREAL Occitanie met en œuvre les politiques de l\'État en matière de transition écologique, d\'énergie et de logement.',
    conditions: '',
    tempsTravail: 'complet',
    versant: 'Fonction publique de l\'État',
    remuneration: '',
    remunerationContractuels: '',
    teletravail: '',
    contact: '',
    adresse: '520 allée Henri II de Montmorency, 34000 Montpellier',
    modeCandidature: 'ats' as const,
    courrielCandidature: '',
    urlCandidature: '',
    pieces: { cv: 'obligatoire', lm: 'facultatif', portfolio: 'non' } as Record<Piece, Exigence>,
    questions: [] as string[],
    processusPersonnalise: false,
    etapesProcessus: [...ETAPES_RECRUTEMENT],
    equipe: [{ nom: UTILISATEUR, role: 'Responsable' as const }],
    canaux: ['csp'],
    publications: {} as Offre['publications'],
    validationEtat: 'non_demandee' as EtatValidation,
    notifications: 'chaque' as const,
  }
}

/** Offre que le compte connecté doit valider : créée par quelqu'un d'autre, validation demandée, il fait partie des valideurs. */
export function aValiderParMoi(o: Offre): boolean {
  return (o.creePar || UTILISATEUR) !== compte.nom && o.validationEtat === 'en_attente'
    && (o.validations ?? []).some(v => v.decision === 'attente' && v.valideurs.includes(compte.nom))
}

/** Contenu de l'annonce proposé à partir d'une fiche : repris tel quel, à adapter pour les candidats. */
export function contenuDepuisFiche(f: Fiche): Pick<Offre, 'titre' | 'categorie' | 'statutPoste' | 'metier' | 'competences' | 'presentation' | 'missions' | 'profil' | 'lieu' | 'teletravail' | 'conditions'> {
  const cle = MOTS_METIER.find(([mot]) => f.intitule.toLowerCase().includes(mot))?.[1]
  const m = METIERS.find(x => x.id === cle)
  return {
    titre: f.intitule,
    categorie: f.categories[0] ?? '',
    statutPoste: '',
    metier: m?.id ?? '',
    competences: [...(m?.competences ?? []), ...f.competences.filter(c => !m?.competences.includes(c))],
    presentation: f.environnement,
    missions: [f.missions, ...f.activites.map(a => `- ${a}`)].filter(Boolean).join('\n'),
    profil: f.profil,
    lieu: f.localisation,
    teletravail: f.teletravail,
    conditions: f.conditions,
  }
}

// --- Stockage de session ---

// Changer la version à chaque modification des données de démo : les onglets déjà ouverts repartent alors des nouvelles
// données au lieu de garder l'ancienne copie (Alice part toujours de « Mes offres », dans le même onglet).
const CLE = 'csplab-proto-offre-autorisation-v12'

interface Base { fiches: Fiche[], offres: Offre[], organisme: Organisme, role: 'recruteur' | 'superviseur' }

function lire(): Base | null {
  try {
    const brut = sessionStorage.getItem(CLE)
    return brut ? JSON.parse(brut) : null
  }
  catch {
    return null
  }
}

/** Jeu de démonstration sans autorisation : brouillons, offres en ligne, offre dépubliée. Sans fiche de poste (MVP). */
function offresMvp(fiches: Fiche[]): Offre[] {
  const f = (id: string) => fiches.find(x => x.id === id)!
  const base = (id: string, ficheId: string, titre?: string): Offre => ({
    ...socle(),
    ...contenuDepuisFiche(f(ficheId)),
    ...(titre ? { titre } : {}),
    profil: contenuDepuisFiche(f(ficheId)).profil || 'Expérience appréciée sur un poste similaire ; goût du travail en équipe et rigueur.',
    id,
    ficheId: '',
    service: f(ficheId).service.split(' — ').at(-1),
    etat: 'brouillon',
    origineContenu: 'manuel',
    creePar: UTILISATEUR,
    statutPoste: 'Poste vacant',
    dateVacance: J(30),
    fondementJuridique: 'Article L332-2 (besoins permanents)',
    remuneration: 'Selon expérience, grille indiciaire',
    creeLe: '2 novembre 2026',
    modifieLe: 'Hier',
    historique: [{ date: '2 novembre 2026', texte: 'Offre créée (formulaire vide)', par: UTILISATEUR }],
  } as Offre)
  const enLigne = (o: Offre, debut: number, fin: number): Offre => ({
    ...o,
    etat: 'publiee',
    dateDebut: J(debut),
    dateFin: J(fin),
    publieeLe: dateLongue(J(debut)),
    modifieLe: dateLongue(J(debut)),
    publications: { csp: { etat: 'publiee', debut: dateLongue(J(debut)), fin: J(fin) } },
    historique: [...o.historique, { date: dateLongue(J(debut)), texte: 'Offre publiée sur Choisir le Service Public', par: UTILISATEUR }],
  })
  // Modifications fictives après publication, pour l'historique d'activité (revue UI, 27/11/2026).
  const avecModifs = (o: Offre, modifs: [number, string, string][]): Offre => ({
    ...o,
    historique: [...o.historique, ...modifs.map(([j, texte, par]) => ({ date: dateLongue(J(j)), texte, par }))],
  })
  // Réponses du circuit (Bureau recrutement, Bureau budget) pour les offres de démonstration.
  const GR = (): ValidationOffre => ({ nom: 'Bureau recrutement', valideurs: ['Camille Moreau', 'Anne Dubois'], decision: 'attente' })
  const GB = (): ValidationOffre => ({ nom: 'Bureau budget', valideurs: ['Paul Martin'], decision: 'attente' })
  const ok = (v: ValidationOffre, par: string, j: number): ValidationOffre => ({ ...v, decision: 'accord', par, le: `${dateLongue(J(j))} à 16:40` })
  const demande = { motifRecrutement: 'Remplacement', agentRemplace: 'Sophie Laurent', motifDepart: 'Mutation' }
  return [
    // Brouillon à compléter (créé hier) : socle incomplet (statut du poste, motif)
    { ...base('OFF-2026-0151', 'FP-SG-2026-007'), statutPoste: '', dateVacance: '', missions: '', creeLe: 'Hier', historique: [{ date: 'Hier', texte: 'Offre créée (formulaire vide)', par: UTILISATEUR }] },
    // Brouillon complet, socle rempli : l'autorisation peut être demandée
    { ...base('OFF-2026-0145', 'FP-DOC-2026-002', 'Chef·fe de projet numérique — démarches en ligne'), nbPostes: '1', dateFin: J(45), motifRecrutement: 'Création de poste', statutPoste: 'Création de poste', dateVacance: '' },
    // En attente d'autorisation, demandée par Camille Moreau : le bureau recrutement a déjà donné son accord
    {
      ...base('OFF-2026-0148', 'FP-SG-2026-007', 'Gestionnaire paie et carrière'),
      ...demande,
      nbPostes: '2',
      dateFin: J(45),
      // Incomplète : pendant l'attente, le demandeur peut finir l'annonce (Alice, 16/12/2026).
      missions: '',
      tempsTravail: '',
      validationEtat: 'en_attente',
      validationDemandeeLe: `${dateLongue(J(-3))} à 10:22`,
      validations: [ok(GR(), 'Anne Dubois', -1), GB()],
      modifieLe: dateLongue(J(-1)),
      historique: [
        { date: dateLongue(J(-6)), texte: 'Offre créée (formulaire vide)', par: UTILISATEUR },
        { date: `${dateLongue(J(-3))} à 10:22`, texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: UTILISATEUR },
        { date: dateLongue(J(-1)), texte: 'Autorisation accordée par Anne Dubois (Bureau recrutement)', par: 'Anne Dubois' },
      ],
    },
    // En attente d'autorisation, demandée par Julien Lefèvre : Camille Moreau est valideuse (Bureau recrutement)
    {
      ...base('OFF-2026-0160', 'FP-SG-2025-031', 'Assistant·e de direction'),
      ...demande,
      agentRemplace: 'Marc Petit',
      motifDepart: 'Départ à la retraite',
      service: 'Secrétariat général',
      creePar: 'Julien Lefèvre',
      equipe: [{ nom: 'Julien Lefèvre', role: 'Responsable' }],
      validationEtat: 'en_attente',
      validationDemandeeLe: 'Aujourd\'hui, 08:15',
      validations: [GR(), GB()],
      creeLe: dateLongue(J(-2)),
      modifieLe: 'Aujourd\'hui, 08:15',
      historique: [
        { date: dateLongue(J(-2)), texte: 'Offre créée (formulaire vide)', par: 'Julien Lefèvre' },
        { date: 'Aujourd\'hui, 08:15', texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: 'Julien Lefèvre' },
      ],
    },
    // Demandes supplémentaires en attente pour tester le traitement par lot côté valideur (point PO du 17/12/2026)
    {
      ...base('OFF-2026-0161', 'FP-DOC-2026-002', 'Chargé·e de mission transition écologique'),
      motifRecrutement: 'Création de poste',
      service: 'Direction Énergie et climat',
      lieu: 'Toulouse (31)',
      creePar: 'Claire Bernard',
      equipe: [{ nom: 'Claire Bernard', role: 'Responsable' }],
      codePoste: 'DREAL-OCC-ECO-0118',
      validationEtat: 'en_attente',
      validationDemandeeLe: `${dateLongue(J(-1))} à 17:05`,
      validations: [ok(GR(), 'Camille Moreau', -1), GB()],
      creeLe: dateLongue(J(-3)),
      modifieLe: `${dateLongue(J(-1))} à 17:05`,
      historique: [
        { date: dateLongue(J(-3)), texte: 'Offre créée (formulaire vide)', par: 'Claire Bernard' },
        { date: `${dateLongue(J(-1))} à 17:05`, texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: 'Claire Bernard' },
        { date: `${dateLongue(J(-1))} à 18:10`, texte: 'Autorisation accordée par Camille Moreau (Bureau recrutement)', par: 'Camille Moreau' },
      ],
    },
    {
      ...base('OFF-2026-0162', 'FP-SG-2026-007', 'Technicien·ne systèmes et réseaux'),
      ...demande,
      agentRemplace: 'Lucie Giraud',
      motifDepart: 'Mobilité interne',
      service: 'Service Numérique',
      lieu: 'Montpellier (34)',
      creePar: 'Nicolas Roux',
      equipe: [{ nom: 'Nicolas Roux', role: 'Responsable' }],
      validationEtat: 'en_attente',
      validationDemandeeLe: 'Aujourd\'hui, 09:40',
      validations: [GR(), GB()],
      creeLe: dateLongue(J(-1)),
      modifieLe: 'Aujourd\'hui, 09:40',
      historique: [
        { date: dateLongue(J(-1)), texte: 'Offre créée (formulaire vide)', par: 'Nicolas Roux' },
        { date: 'Aujourd\'hui, 09:40', texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: 'Nicolas Roux' },
      ],
    },
    // Correction demandée par le bureau budget ; l'accord du bureau recrutement reste acquis
    {
      ...base('OFF-2026-0153', 'FP-SG-2023-010', 'Chargé·e d\'accueil — site de Sète'),
      ...demande,
      lieu: 'Sète (34)',
      nbPostes: '3',
      validationEtat: 'non_demandee',
      validationDemandeeLe: `${dateLongue(J(-5))} à 14:05`,
      validations: [ok(GR(), 'Anne Dubois', -4), { ...GB() }],
      correction: { nom: 'Bureau budget', par: 'Paul Martin', le: `${dateLongue(J(-2))} à 15:10`, commentaire: '', champs: { nbPostes: '3', motifRecrutement: 'Remplacement' }, commentaires: { nbPostes: 'Le schéma d\'emploi prévoit 2 postes d\'accueil à Sète, pas 3.', motifRecrutement: 'Les contrats en cours se terminent : ce sont des renouvellements, pas des remplacements.' } },
      historique: [
        { date: dateLongue(J(-7)), texte: 'Offre créée (formulaire vide)', par: UTILISATEUR },
        { date: `${dateLongue(J(-5))} à 14:05`, texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: UTILISATEUR },
        { date: dateLongue(J(-4)), texte: 'Autorisation accordée par Anne Dubois (Bureau recrutement)', par: 'Anne Dubois' },
        { date: `${dateLongue(J(-2))} à 15:10`, texte: 'Correction demandée par Paul Martin (Bureau budget) : Nombre de postes « Le schéma d\'emploi prévoit 2 postes d\'accueil à Sète, pas 3. » ; Motif de recrutement « Les contrats en cours se terminent : ce sont des renouvellements, pas des remplacements. »', par: 'Paul Martin' },
      ],
    },
    // Autorisée, annonce complète : il reste à publier ; les valideurs ont rempli code poste, RIFSEEP et cycle
    {
      ...base('OFF-2026-0158', 'FP-DOC-2026-002', 'Chargé·e d\'études statistiques'),
      motifRecrutement: 'Vacance de poste',
      dateFin: J(40),
      codePoste: 'DREAL-OCC-STAT-0042',
      groupeRifseep: 'Groupe 3',
      cycleTravail: 'Cycle 38 h 30 hebdomadaires, avec RTT',
      validationEtat: 'validee',
      validationDemandeeLe: `${dateLongue(J(-8))} à 09:30`,
      validationObtenueLe: `${dateLongue(J(-2))} à 16:40`,
      validations: [ok(GR(), 'Anne Dubois', -6), ok(GB(), 'Paul Martin', -2)],
      historique: [
        { date: dateLongue(J(-10)), texte: 'Offre créée (formulaire vide)', par: UTILISATEUR },
        { date: `${dateLongue(J(-8))} à 09:30`, texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: UTILISATEUR },
        { date: dateLongue(J(-6)), texte: 'Autorisation accordée par Anne Dubois (Bureau recrutement)', par: 'Anne Dubois' },
        { date: dateLongue(J(-2)), texte: 'Autorisation accordée par Paul Martin (Bureau budget) — recrutement autorisé', par: 'Paul Martin' },
      ],
    },
    // Autorisée avant d'être complète (Alice, 16/12/2026) : le demandeur finit l'annonce, puis publie
    {
      ...base('OFF-2026-0159', 'FP-SG-2023-010', 'Chargé·e d\'accueil — site de Perpignan'),
      ...demande,
      lieu: 'Perpignan (66)',
      creeLe: dateLongue(J(-4)),
      missions: '',
      tempsTravail: '',
      codePoste: 'DREAL-OCC-ACC-0017',
      groupeRifseep: 'Groupe 2',
      cycleTravail: 'Cycle 38 h 30 hebdomadaires, avec RTT',
      validationEtat: 'validee',
      validationDemandeeLe: `${dateLongue(J(-4))} à 17:02`,
      validationObtenueLe: `${dateLongue(J(-1))} à 16:40`,
      validations: [ok(GR(), 'Anne Dubois', -3), ok(GB(), 'Paul Martin', -1)],
      modifieLe: dateLongue(J(-1)),
      historique: [
        { date: dateLongue(J(-4)), texte: 'Offre créée (formulaire vide)', par: UTILISATEUR },
        { date: `${dateLongue(J(-4))} à 17:02`, texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: UTILISATEUR },
        { date: `${dateLongue(J(-3))} à 16:40`, texte: 'Autorisation accordée par Anne Dubois (Bureau recrutement)', par: 'Anne Dubois' },
        { date: `${dateLongue(J(-1))} à 16:40`, texte: 'Autorisation accordée par Paul Martin (Bureau budget) — recrutement autorisé', par: 'Paul Martin' },
      ],
    },
    // Refusée : état final, consultable, à dupliquer pour relancer
    {
      ...base('OFF-2026-0140', 'FP-SG-2025-031', 'Chargé·e de mission mobilités'),
      motifRecrutement: 'Création de poste',
      statutPoste: 'Création de poste',
      dateVacance: '',
      validationEtat: 'refusee',
      validationDemandeeLe: `${dateLongue(J(-12))} à 11:48`,
      validations: [ok(GR(), 'Anne Dubois', -11), { ...GB(), decision: 'refus', par: 'Paul Martin', le: `${dateLongue(J(-9))} à 09:15`, commentaire: 'Pas de création de poste possible sur le programme 217 cette année.' }],
      historique: [
        { date: dateLongue(J(-14)), texte: 'Offre créée (formulaire vide)', par: UTILISATEUR },
        { date: `${dateLongue(J(-12))} à 11:48`, texte: 'Autorisation demandée (Bureau recrutement, Bureau budget)', par: UTILISATEUR },
        { date: dateLongue(J(-11)), texte: 'Autorisation accordée par Anne Dubois (Bureau recrutement)', par: 'Anne Dubois' },
        { date: dateLongue(J(-9)), texte: 'Recrutement refusé par Paul Martin (Bureau budget) : « Pas de création de poste possible sur le programme 217 cette année. »', par: 'Paul Martin' },
      ],
    },
    // Brouillon issu d'une duplication (nombre de postes, dates et champs d'autorisation remis à zéro)
    { ...base('OFF-2026-0156', 'FP-SG-2023-010', 'Chargé·e d\'accueil — site de Nîmes'), origineContenu: 'duplication', sourceOffreId: 'OFF-2026-0122', lieu: 'Nîmes (30)', dateVacance: '', creeLe: 'Aujourd\'hui, 09:12', modifieLe: 'Aujourd\'hui, 09:12', historique: [{ date: 'Aujourd\'hui, 09:12', texte: 'Offre créée par duplication de OFF-2026-0122', par: UTILISATEUR }] },
    // En ligne, se termine dans 4 jours
    avecModifs(enLigne({ ...base('OFF-2026-0118', 'FP-SG-2025-031', 'Assistant·e administratif·ve au service Aménagement'), service: 'Service Aménagement', responsables: ['Camille Moreau', 'Julien Lefèvre'] }, -26, 4), [
      [-20, '« Le poste » modifié : Descriptif du poste', 'Julien Lefèvre'],
      [-9, '« L\'environnement de travail » modifié : Télétravail, Rémunération des fonctionnaires', 'Camille Moreau'],
    ]),
    // En ligne, publication en cours
    avecModifs(enLigne({ ...base('OFF-2026-0131', 'FP-SG-2026-007', 'Gestionnaire de paie — renfort contractuels'), responsables: ['Camille Moreau'] }, -6, 24), [
      [-4, '« Le profil recherché » modifié : Niveau d\'expérience', 'Julien Lefèvre'],
      [-1, '« Le métier » modifié : Métier, Compétences, Famille de métiers', 'Camille Moreau'],
    ]),
    // Dépubliée automatiquement à la date de fin, prolongeable
    {
      ...base('OFF-2026-0122', 'FP-SG-2023-010', 'Chargé·e d\'accueil — site de Montpellier'),
      lieu: 'Montpellier (34)',
      etat: 'retiree',
      responsables: ['Camille Moreau'],
      dateDebut: J(-34),
      dateFin: J(-3),
      publieeLe: dateLongue(J(-34)),
      retireeLe: dateLongue(J(-3)),
      modifieLe: dateLongue(J(-3)),
      publications: { csp: { etat: 'arretee', debut: dateLongue(J(-34)), fin: J(-3) } },
      historique: [
        { date: dateLongue(J(-36)), texte: 'Offre créée (formulaire vide)', par: 'Camille Moreau' },
        { date: dateLongue(J(-34)), texte: 'Offre publiée sur Choisir le Service Public', par: 'Camille Moreau' },
        { date: dateLongue(J(-3)), texte: 'Retrait automatique à la date limite' },
      ],
    },
    // En pause à la main, avant la date de fin : l'échéance existe encore (colonne « Fin de publication »)
    {
      ...base('OFF-2026-0129', 'FP-DOC-2026-002', 'Chargé·e de communication interne'),
      lieu: 'Toulouse (31)',
      etat: 'retiree',
      responsables: ['Nadia Benali'],
      dateDebut: J(-15),
      dateFin: J(12),
      publieeLe: dateLongue(J(-15)),
      retireeLe: dateLongue(J(-5)),
      modifieLe: dateLongue(J(-5)),
      publications: { csp: { etat: 'arretee', debut: dateLongue(J(-15)), fin: J(12) } },
      historique: [
        { date: dateLongue(J(-16)), texte: 'Offre créée (formulaire vide)', par: 'Camille Moreau' },
        { date: dateLongue(J(-15)), texte: 'Offre publiée sur Choisir le Service Public', par: 'Camille Moreau' },
        { date: dateLongue(J(-5)), texte: 'Offre mise en pause', par: 'Nadia Benali' },
      ],
    },
    // Offres téléversées (revue UI, 27/11/2026) : publiées, mais candidatures gérées hors de l'ATS et sans recrutement.
    // Versées automatiquement par API (retour Alice, 01/12/2026) : personne n'en est responsable ni auteur, et la
    // publication sur Choisir le Service Public est automatique.
    // Contenu et liens fictifs.
    {
      ...enLigne({ ...base('OFF-2026-0112', 'FP-DOC-2026-002', 'Juriste en droit de l\'environnement'), lieu: 'Montpellier (34)', service: 'Service Juridique', creePar: '', nbPostes: '1' }, -10, 20),
      origineContenu: 'televersement',
      modeCandidature: 'externe',
      urlCandidature: 'https://recrutement.exemple.gouv.fr/juriste-environnement',
      responsables: [],
      equipe: [],
      historique: [
        { date: dateLongue(J(-10)), texte: 'Offre versée par API depuis juriste-environnement.pdf' },
        { date: dateLongue(J(-10)), texte: 'Offre publiée sur Choisir le Service Public' },
      ],
    },
    {
      ...enLigne({ ...base('OFF-2026-0107', 'FP-SG-2025-031', 'Chargé·e de mission eau et milieux aquatiques'), lieu: 'Toulouse (31)', service: 'Service Eau et biodiversité', creePar: '', nbPostes: '1' }, -3, 27),
      origineContenu: 'televersement',
      modeCandidature: 'courriel',
      courrielCandidature: 'recrutement.eau@exemple.gouv.fr',
      responsables: [],
      equipe: [],
      historique: [
        { date: dateLongue(J(-3)), texte: 'Offre versée par API depuis mission-eau.docx' },
        { date: dateLongue(J(-3)), texte: 'Offre publiée sur Choisir le Service Public' },
      ],
    },
    // Archivée : recrutement terminé
    {
      ...base('OFF-2026-0098', 'FP-SG-2025-031', 'Technicien·ne bâtiment'),
      lieu: 'Montpellier (34)',
      etat: 'archivee',
      responsables: ['Julien Lefèvre'],
      dateDebut: J(-75),
      dateFin: J(-45),
      publieeLe: dateLongue(J(-75)),
      retireeLe: dateLongue(J(-45)),
      archiveeLe: dateLongue(J(-10)),
      modifieLe: dateLongue(J(-10)),
      publications: { csp: { etat: 'arretee', debut: dateLongue(J(-75)), fin: J(-45) } },
      historique: [
        { date: dateLongue(J(-77)), texte: 'Offre créée (formulaire vide)', par: 'Camille Moreau' },
        { date: dateLongue(J(-75)), texte: 'Offre publiée sur Choisir le Service Public', par: 'Camille Moreau' },
        { date: dateLongue(J(-45)), texte: 'Retrait automatique à la date limite' },
        { date: dateLongue(J(-10)), texte: 'Offre archivée', par: 'Julien Lefèvre' },
      ],
    },
  ]
}

function organismeInitial(): Organisme {
  return {
    nom: 'DREAL Occitanie',
    versant: 'Fonction publique de l\'État',
    departement: 'Haute-Garonne (31)',
    presentation: 'La DREAL Occitanie met en œuvre les politiques de l\'État en matière de transition écologique, d\'énergie, de logement et de prévention des risques, auprès des 13 départements de la région. Ses 900 agents, répartis entre Toulouse, Montpellier et les unités départementales, conjuguent expertise technique et proximité des territoires.\n\nRejoindre la DREAL, c\'est agir concrètement pour l\'environnement, dans un cadre de travail qui favorise le télétravail, la formation et l\'équilibre entre vie professionnelle et vie personnelle.',
    pageEmployeur: 'https://www.choisirleservicepublic.gouv.fr/employeur/dreal-occitanie',
    superviseur: 'Isabelle Fournier',
    // Circuit d'autorisation (doc PO, section 4) : deux autorisations en parallèle, toutes requises ; l'accord d'un seul
    // valideur suffit pour chacune. Camille Moreau, le compte connecté, est valideur du bureau recrutement : elle voit
    // aussi les offres des autres à autoriser.
    validationActive: true,
    groupes: [
      { nom: 'Bureau recrutement', valideurs: ['Camille Moreau', 'Anne Dubois'] },
      { nom: 'Bureau budget', valideurs: ['Paul Martin'] },
    ],
    etapesRecrutement: [...ETAPES_RECRUTEMENT],
    agents: [
      { nom: 'Camille Moreau', creer: true, publier: true, autoriser: true },
      { nom: 'Nadia Benali', creer: true, publier: true, autoriser: false },
      { nom: 'Julien Lefèvre', creer: true, publier: false, autoriser: false },
      { nom: 'Anne Dubois', creer: false, publier: false, autoriser: true },
      { nom: 'Paul Martin', creer: false, publier: false, autoriser: true },
      { nom: 'Claire Morel', creer: true, publier: true, autoriser: true },
      { nom: 'Hélène Robert', creer: false, publier: false, autoriser: false },
    ],
    journal: [
      { date: '3 septembre 2026', texte: 'Droits « Créer » et « Publier » attribués par Isabelle Fournier' },
    ],
  }
}

function initial(): Base {
  const fiches = fichesInitiales()
  return { fiches, offres: avecAutorisation(avecDatesCreation(avecRecrutements(offresMvp(fiches)))), organisme: organismeInitial(), role: 'recruteur' }
}

/** Offres déjà publiées (hors téléversées) : elles ont été autorisées avant leur publication. */
function avecAutorisation(offres: Offre[]): Offre[] {
  for (const o of offres) {
    if (o.etat !== 'brouillon' && o.origineContenu !== 'televersement') {
      o.motifRecrutement ||= 'Vacance de poste'
      o.validationEtat = 'validee'
      o.validations = [
        { nom: 'Bureau recrutement', valideurs: ['Camille Moreau', 'Anne Dubois'], decision: 'accord', par: 'Anne Dubois', le: o.creeLe },
        { nom: 'Bureau budget', valideurs: ['Paul Martin'], decision: 'accord', par: 'Paul Martin', le: o.creeLe },
      ]
      o.socleAutorise = valeursSocle(o)
    }
  }
  for (const o of offres.filter(x => x.validationEtat === 'validee' && !x.socleAutorise)) {
    o.socleAutorise = valeursSocle(o)
  }
  return offres
}

// Colonne « Statut » (Alice, 30/11/2026) : « Créée manuellement le… », « Téléversée le… ». Dates de démo mises en
// cohérence : une offre téléversée est créée le jour de sa publication ; une offre créée à la main, quelques jours avant.
function avecDatesCreation(offres: Offre[]): Offre[] {
  for (const o of offres) {
    if (o.etat === 'brouillon' || !o.dateDebut) {
      continue
    }
    if (o.origineContenu === 'televersement') {
      o.creeLe = dateLongue(o.dateDebut)
    }
    else {
      o.creeLe = dateLongue(plusJours(o.dateDebut, -5))
    }
  }
  return offres
}

// Quelques recrutements en cours de plus (offres déjà publiées), pour que « Mes recrutements » ressemble à l'outil actuel.
function avecRecrutements(offres: Offre[]): Offre[] {
  const modele = offres.find(o => o.id === 'OFF-2026-0131')
  if (!modele) {
    return offres
  }
  const autres: [string, string, number, number, string[], string, string][] = [
    // Responsables en invitation (courriel) : règles d'affichage du 01/12/2026.
    ['OFF-2026-0139', 'Instructeur·rice des autorisations d\'urbanisme', -2, 28, ['Camille Farce', 'samuel.loars@developpement-durable.gouv.fr', 'Inès Garnier'], 'Service Aménagement', 'Montpellier (34)'],
    ['OFF-2026-0136', 'Responsable d\'unité biodiversité', -2, 40, ['nadia.roux@developpement-durable.gouv.fr'], 'Service Biodiversité', 'Toulouse (31)'],
    ['OFF-2026-0127', 'Chargé·e d\'études risques naturels', -22, 9, [], 'Service Risques naturels', 'Nîmes (30)'],
  ]
  const copies = autres.map(([id, titre, debut, fin, responsables, service, lieu]) => ({
    ...structuredClone(modele),
    id,
    titre,
    ficheId: '',
    service,
    lieu,
    responsables,
    dateDebut: J(debut),
    dateFin: J(fin),
    publieeLe: dateLongue(J(debut)),
    modifieLe: dateLongue(J(Math.max(debut, -3))),
    publications: { csp: { etat: 'publiee' as const, debut: dateLongue(J(debut)), fin: J(fin) } },
    historique: [{ date: dateLongue(J(debut)), texte: 'Offre publiée sur Choisir le Service Public' }],
  }))
  for (const o of offres) {
    if (o.id === 'OFF-2026-0131') {
      o.responsables = ['Camille Moreau']
    }
    if (o.id === 'OFF-2026-0118') {
      o.responsables = ['Camille Moreau', 'Julien Lefèvre']
    }
  }
  // Offre téléversée, candidatures gérées hors ATS (revue UI, 27/11/2026). Lien fictif. Une offre créée dans l'ATS
  // y gère toujours ses candidatures (retour PO, 27/11/2026).
  const horsAts = copies.find(c => c.id === 'OFF-2026-0127')
  if (horsAts) {
    Object.assign(horsAts, { origineContenu: 'televersement', modeCandidature: 'externe', urlCandidature: 'https://recrutement.exemple.gouv.fr/risques-naturels', equipe: [] })
  }
  return [...offres, ...copies]
}

// Lieux du jeu de démonstration : une adresse géolocalisée par ville (retour PO, F9).
const GEO: Record<string, [string, string]> = {
  'Montpellier (34)': ['520 allée Henri II de Montmorency, 34000 Montpellier', '43,6119 · 3,8999'],
  'Toulouse (31)': ['1 rue de la Cité administrative, 31000 Toulouse', '43,6106 · 1,4436'],
  'Nîmes (30)': ['5 rue Saint-Rémy, 30000 Nîmes', '43,8336 · 4,3591'],
  'Sète (34)': ['1 quai de la Résistance, 34200 Sète', '43,4045 · 3,6960'],
  'Perpignan (66)': ['24 quai Sadi-Carnot, 66000 Perpignan', '42,7010 · 2,8940'],
}
function avecLieux(b: Base): Base {
  for (const o of b.offres) {
    if (!o.lieux && !o.sansLieuFixe) {
      o.lieux = o.lieu.split(',').map(v => v.trim()).filter(Boolean).map(v => ({ adresse: GEO[v]?.[0] ?? v, ville: v, geo: GEO[v]?.[1] }))
    }
  }
  return b
}

export const db = reactive(lire() ?? avecLieux(initial()))

export function sauvegarder() {
  try {
    sessionStorage.setItem(CLE, JSON.stringify(db))
  }
  catch {
    // Stockage indisponible : le prototype reste utilisable, sans persistance.
  }
}

export function reinitialiser() {
  const neuf = initial()
  db.fiches.splice(0, db.fiches.length, ...neuf.fiches)
  db.offres.splice(0, db.offres.length, ...neuf.offres)
  Object.assign(db.organisme, neuf.organisme)
  db.role = 'recruteur'
  sauvegarder()
}

export function heure(): string {
  return new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })
}

/** « le 12 octobre 2026 » ou « aujourd'hui, 14:25 ». */
export function le(date: string | undefined): string {
  if (!date) {
    return ''
  }
  return /^(?:Aujourd'hui|Hier)/.test(date) ? date.charAt(0).toLowerCase() + date.slice(1) : `le ${date}`
}

/** « le 13 décembre 2026 à 10:22 » : date complète, même le jour même, pour suivre une demande dans le temps (Alice, 16/12/2026). */
export function leComplet(date: string | undefined): string {
  return le(date?.replace(/^Aujourd'hui, /, `${dateLongue(aujourdhui())} à `))
}

const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']

/** Clé de tri d'une date affichée (« 12 octobre 2026 », « Hier, 16:12 », « Aujourd'hui, 14:25 »). */
export function dateTri(date: string): string {
  if (date.startsWith('Aujourd')) {
    return `9-${date.slice(-5)}`
  }
  if (date.startsWith('Hier')) {
    return `8-${date.slice(-5)}`
  }
  const [j, m, a] = date.split(' ')
  return `${a}-${String(MOIS.indexOf(m ?? '') + 1).padStart(2, '0')}-${(j ?? '').padStart(2, '0')}`
}

export function maintenant(): string {
  return `Aujourd'hui, ${heure()}`
}

/** Droit de créer et de rédiger des offres : un valideur ne l'a pas forcément. */
export function peutCreer(): boolean {
  return Boolean(db.organisme.agents.find(a => a.nom === compte.nom)?.creer)
}

export const fiche = (id: string) => db.fiches.find(f => f.id === id)
export const offre = (id: string) => db.offres.find(o => o.id === id)
export const offresDe = (ficheId: string) => db.offres.filter(o => o.ficheId === ficheId)

export function journal(o: Offre, texte: string, par: string | undefined = compte.nom) {
  o.modifieLe = maintenant()
  o.historique.push({ date: maintenant(), texte, par })
  sauvegarder()
}

/** Modification d'un bloc de la page de l'offre, avec les champs changés (historique d'activité). */
export function noterModification(o: Offre, bloc: string, champs: string[]) {
  journal(o, `« ${bloc} » modifié${champs.length ? ` : ${champs.join(', ')}` : ''}`)
}

function prochainNumero(prefixe: string, liste: { id: string }[], min = 150) {
  const max = Math.max(min, ...liste.map(x => Number(x.id.slice(-3)) || 0))
  return `${prefixe}${String(max + 1).padStart(3, '0')}`
}

export function nouvelleFiche(partiel: Partial<Fiche>, origine: OrigineFiche, evenement: string): Fiche {
  const f: Fiche = {
    id: prochainNumero('FP-SG-2026-', db.fiches.filter(x => x.id.startsWith('FP-SG-2026-')), 0),
    intitule: '',
    service: '',
    localisation: '',
    categories: [],
    statuts: [],
    codePoste: '',
    missions: '',
    activites: [],
    competences: [],
    profil: '',
    environnement: '',
    teletravail: '',
    conditions: '',
    origine,
    statut: 'active',
    modifieLe: maintenant(),
    historique: [{ date: maintenant(), texte: evenement }],
    ...partiel,
  }
  if (origine === 'document') {
    f.id = prochainNumero('FP-DOC-2026-', db.fiches.filter(x => x.id.startsWith('FP-DOC-2026-')), 0)
  }
  db.fiches.unshift(f)
  sauvegarder()
  return f
}

/** Les données de contexte (informations internes, dates de publication) ne sont jamais reprises. */
/**
 * Nouvelle offre : depuis une fiche (contenu proposé), un formulaire vide (saisie de départ) ou une offre reprise.
 * La fiche est facultative. Les données de contexte (date de vacance, motif, agent remplacé, code poste,
 * nombre de postes, dates, commentaires de validation) ne sont jamais reprises.
 */
// Formulaire vide : aucun champ pré-rempli (retour Alice du 25/11/2026) — ni nature de l'emploi, temps de travail,
// nombre de postes, descriptif de l'employeur, adresse, ni pièces demandées (toutes « Non demandé »).
// Duplication : le nombre de postes est vidé.
export function nouvelleOffre(f: Fiche | undefined, origineContenu: OrigineContenu, depuis?: Offre, saisie?: Partial<Offre>): Offre {
  const annonce = depuis
    ? {
        titre: depuis.titre,
        service: depuis.service,
        categorie: depuis.categorie,
        statutPoste: depuis.statutPoste,
        ouvertA: [...depuis.ouvertA],
        fondementJuridique: depuis.fondementJuridique,
        metier: depuis.metier,
        competences: [...depuis.competences],
        descriptifEmployeur: depuis.descriptifEmployeur,
        presentation: depuis.presentation,
        missions: depuis.missions,
        profil: depuis.profil,
        conditions: depuis.conditions,
        tempsTravail: depuis.tempsTravail,
        remuneration: depuis.remuneration,
        remunerationContractuels: depuis.remunerationContractuels,
        teletravail: depuis.teletravail,
        lieu: depuis.lieu,
        lieux: depuis.lieux?.map(l => ({ ...l })),
        sansLieuFixe: depuis.sansLieuFixe,
        adresse: depuis.adresse,
        languesListe: depuis.languesListe?.map(l => ({ ...l })),
        diplomeEtat: depuis.diplomeEtat,
        specialisation: depuis.specialisation,
        versant: depuis.versant,
        natureContrat: depuis.natureContrat,
        niveauExperience: depuis.niveauExperience,
        niveauEtudes: depuis.niveauEtudes,
        langues: depuis.langues,
        management: depuis.management,
        corps: depuis.corps,
        grade: depuis.grade,
        infosComplementaires: depuis.infosComplementaires,
        // Mode de candidature repris (Alice, 16/12/2026), sauf d'une offre téléversée : la copie est créée dans l'ATS.
        ...(depuis.origineContenu === 'televersement' ? { modeCandidature: 'ats' as const } : { modeCandidature: depuis.modeCandidature, courrielCandidature: depuis.courrielCandidature, urlCandidature: depuis.urlCandidature }),
        pieces: { ...depuis.pieces },
        questions: [...depuis.questions],
      }
    : f ? contenuDepuisFiche(f) : ({ titre: '', categorie: '', statutPoste: '', metier: '', competences: [], presentation: '', missions: '', profil: '', lieu: '', ouvertA: [], tempsTravail: '', descriptifEmployeur: '', adresse: '', lieux: [], pieces: { cv: 'non', lm: 'non', portfolio: 'non' }, ...saisie } as Partial<Offre>)
  const texte = {
    fiche: `Offre créée depuis la fiche ${f?.id}`,
    fichier: `Offre créée depuis un fichier (fiche ${f?.id})`,
    manuel: 'Offre créée depuis un formulaire vide, sans fiche de poste',
    televersement: 'Offre téléversée',
    duplication: `Offre créée par duplication de ${depuis?.id} — données de contexte non reprises`,
  }[origineContenu]
  const o = {
    ...socle(),
    ...annonce,
    nbPostes: '',
    creePar: compte.nom,
    id: `OFF-2026-0${prochainNumero('', db.offres.filter(x => x.id.startsWith('OFF-2026-')))}`,
    ficheId: f?.id ?? '',
    etat: 'brouillon',
    origineContenu,
    sourceOffreId: depuis?.id,
    creeLe: maintenant(),
    modifieLe: maintenant(),
    historique: [{ date: maintenant(), texte }],
  } as Offre
  db.offres.unshift(o)
  f?.historique.push({ date: maintenant(), texte: `Offre ${o.id} rattachée` })
  sauvegarder()
  return o
}

// --- Propositions de modification des valideurs ---

/** Champs suivis par section, avec leur libellé, pour calculer les différences d'une proposition. */
export const CHAMPS_SECTION: Record<Proposition['section'], Record<string, string>> = {
  annonce: {
    titre: 'Titre de l\'offre',
    versant: 'Versant',
    nbPostes: 'Nombre de postes',
    lieu: 'Lieu',
    ouvertA: 'Nature de l\'emploi',
    categorie: 'Catégorie',
    fondementJuridique: 'Fondement juridique',
    natureContrat: 'Nature du contrat',
    statutPoste: 'Statut du poste',
    dateVacance: 'Date de vacance',
    corps: 'Corps',
    grade: 'Grade',
    tempsTravail: 'Temps de travail',
    teletravail: 'Télétravail',
    management: 'Management',
    remuneration: 'Rémunération des fonctionnaires',
    remunerationContractuels: 'Rémunération des contractuels',
    conditions: 'Conditions particulières',
    referenceInterne: 'Référence interne',
    referenceFranceTravail: 'Référence France Travail',
    codePoste: 'Code poste',
    motifRecrutement: 'Motif de recrutement',
    motifDepart: 'Motif de départ',
    agentRemplace: 'Agent remplacé',
    groupeRifseep: 'Groupe RIFSEEP',
    cycleTravail: 'Cycle de travail',
    descriptifEmployeur: 'Description de l\'employeur',
    presentation: 'Descriptif du service',
    missions: 'Missions',
    metier: 'Métier',
    competences: 'Compétences',
    profil: 'Expérience et diplômes attendus',
    niveauExperience: 'Niveau d\'expérience',
    niveauEtudes: 'Niveau d\'études',
    langues: 'Langues',
    infosComplementaires: 'Informations complémentaires',
  },
  candidature: { modeCandidature: 'Mode de candidature', courrielCandidature: 'Adresse de réception', urlCandidature: 'Lien de candidature', pieces: 'Pièces demandées', questions: 'Questions aux candidats' },
  publication: { dateDebut: 'Début de publication', dateFin: 'Fin de publication', urgence: 'Recrutement urgent', diffusion: 'Type de diffusion', canaux: 'Sites de diffusion' },
}

/** Différences entre l'offre et la copie modifiée par le valideur, pour une section. */
export function differences(o: Offre, copie: Offre, section: Proposition['section']): ChangementChamp[] {
  const champs = CHAMPS_SECTION[section]
  const rec = (x: Offre) => x as unknown as Record<string, unknown>
  return Object.entries(champs)
    .filter(([cle]) => JSON.stringify(rec(o)[cle] ?? '') !== JSON.stringify(rec(copie)[cle] ?? ''))
    .map(([cle, libelle]) => ({ cle, libelle, avant: rec(o)[cle] ?? '', apres: JSON.parse(JSON.stringify(rec(copie)[cle] ?? '')) }))
}

/** Valeur lisible d'un champ (listes, pièces, booléens). */
export function valeurLisible(v: unknown): string {
  if (Array.isArray(v)) {
    return v.length ? v.join(', ') : '(vide)'
  }
  if (v && typeof v === 'object') {
    return Object.entries(v as Record<string, string>).map(([k, x]) => `${k} : ${x}`).join(', ')
  }
  if (typeof v === 'boolean') {
    return v ? 'Oui' : 'Non'
  }
  return v === '' || v === undefined || v === null ? '(vide)' : String(v)
}

export function decider(o: Offre, ip: number, ic: number, statut: 'acceptee' | 'ignoree') {
  const c = o.propositions?.[ip]?.champs[ic]
  if (!c) {
    return
  }
  c.statut = statut
  if (statut === 'acceptee') {
    (o as unknown as Record<string, unknown>)[c.cle] = JSON.parse(JSON.stringify(c.apres))
  }
  journal(o, `${statut === 'acceptee' ? 'Proposition acceptée' : 'Proposition ignorée'} (${o.propositions![ip]!.par}) : ${c.libelle}`)
}

// --- Circuit d'autorisation (doc PO « Création manuelle des offres », section 4) ---
// L'état de l'autorisation se suit dans `validationEtat` : non demandée (brouillon), en attente, autorisée, refusée.

/** Libellés des champs du socle visés par la correction et pas encore modifiés depuis. */
export function champsACorriger(o: Offre): string[] {
  const c = o.validationEtat === 'non_demandee' ? o.correction?.champs : undefined
  if (!c) {
    return []
  }
  const v = valeursSocle(o)
  return SOCLE.filter(s => s.cle in c && v[s.cle] === c[s.cle]).map(s => s.label)
}

/** Ce que le valideur demande de corriger, champ par champ : `fait` dès que la valeur a changé (Alice, 16/12/2026). */
export function corrections(o: Offre): { cle: string, label: string, commentaire: string, fait: boolean }[] {
  const reste = champsACorriger(o)
  return SOCLE.filter(s => o.correction?.champs && s.cle in o.correction.champs)
    .map(s => ({ cle: s.cle, label: s.label, commentaire: o.correction!.commentaires?.[s.cle] ?? '', fait: !reste.includes(s.label) }))
}

export function valeursSocle(o: Offre): Record<string, string> {
  return Object.fromEntries(SOCLE.map(c => [c.cle, String(o[c.cle] ?? '') + (c.cle === 'dateVacance' && o.dateVacanceInconnue ? ' (non connue)' : '')]))
}

/** Champs du socle modifiés depuis l'autorisation. */
export function socleModifie(o: Offre): string[] {
  if (o.validationEtat !== 'validee' || !o.socleAutorise) {
    return []
  }
  const v = valeursSocle(o)
  return SOCLE.filter(c => v[c.cle] !== o.socleAutorise![c.cle]).map(c => c.label)
}

/** Remet les champs du socle tels qu'ils étaient autorisés (« Annuler » dans l'avertissement). */
export function restaurerSocle(o: Offre) {
  const s = o.socleAutorise
  if (!s) {
    return
  }
  for (const c of SOCLE) {
    const brut = s[c.cle] ?? ''
    if (c.cle === 'dateVacance') {
      o.dateVacanceInconnue = brut.endsWith(' (non connue)')
      o.dateVacance = brut.replace(' (non connue)', '')
    }
    else {
      (o as unknown as Record<string, string>)[c.cle] = brut
    }
  }
}

export function estValideurOrganisme(nom = compte.nom): boolean {
  return db.organisme.validationActive && db.organisme.groupes.some(g => g.valideurs.includes(nom))
}

export function decisionValideur(o: Offre, nom = compte.nom): { decision: 'accord' | 'refus' | 'correction', le?: string, nomGroupe: string } | null {
  const v = (o.validations ?? []).find(x => x.valideurs.includes(nom) && x.decision !== 'attente')
  if (v && (v.decision === 'accord' || v.decision === 'refus')) {
    return { decision: v.decision, le: v.le, nomGroupe: v.nom }
  }
  if (o.correction && o.correction.par === nom) {
    return { decision: 'correction', le: o.correction.le, nomGroupe: o.correction.nom }
  }
  return null
}

/**
 * Compte connecté valideur de l'offre : désigné dans une autorisation du circuit de l'offre. Hypothèse du proto
 * (Alice, 11/12/2026, à confirmer) : on ne répond pas à sa propre demande, même en étant valideur.
 */
export function estValideur(o: Offre, nom = compte.nom): boolean {
  if ((o.creePar || UTILISATEUR) === nom) {
    return false
  }
  return (o.validations ?? db.organisme.groupes).some(v => v.valideurs.includes(nom))
}

/** Demande possible dès que le socle est rempli (contrôlé par l'écran). Les accords déjà donnés restent acquis. */
export function demanderValidation(o: Offre) {
  const avant = o.validations ?? []
  o.validations = db.organisme.groupes.map((g) => {
    const acquis = avant.find(v => v.nom === g.nom && v.decision === 'accord')
    return acquis ?? { nom: g.nom, valideurs: [...g.valideurs], decision: 'attente' }
  })
  o.correction = undefined
  o.validationDemandeeLe = maintenant()
  o.validationDemandeePar = compte.nom
  journal(o, `Autorisation demandée (${o.validations.map(v => v.nom).join(', ')})`)
  if (o.validations.every(v => v.decision === 'accord')) {
    autorisee(o)
  }
  else {
    o.validationEtat = 'en_attente'
  }
}

function autorisee(o: Offre) {
  o.validationEtat = 'validee'
  o.validationObtenueLe = maintenant()
  o.socleAutorise = valeursSocle(o)
}

/** Le Responsable retire sa demande : l'offre repasse en brouillon. */
export function retirerDemande(o: Offre) {
  o.validationEtat = 'non_demandee'
  journal(o, 'Demande d\'autorisation retirée')
}

/** Réponse d'un valideur : autoriser, demander une correction ou refuser (commentaire obligatoire pour les deux derniers). */
export function repondre(o: Offre, i: number, decision: 'accord' | 'correction' | 'refus', par: string, commentaire?: string, commentaires: Record<string, string> = {}) {
  const v = o.validations![i]!
  if (decision === 'correction') {
    o.validationEtat = 'non_demandee'
    const valeurs = valeursSocle(o)
    o.correction = { nom: v.nom, par, le: maintenant(), commentaire: commentaire ?? '', champs: Object.fromEntries(Object.keys(commentaires).map(c => [c, valeurs[c] ?? ''])), commentaires }
    const details = [...corrections(o).map(c => `${c.label} « ${c.commentaire} »`), ...(commentaire ? [`« ${commentaire} »`] : [])]
    journal(o, `Correction demandée par ${par} (${v.nom}) : ${details.join(' ; ')}`, par)
    return
  }
  v.decision = decision
  v.par = par
  v.le = maintenant()
  v.commentaire = commentaire
  if (decision === 'refus') {
    o.validationEtat = 'refusee'
    journal(o, `Recrutement refusé par ${par} (${v.nom}) : « ${commentaire} »`, par)
  }
  else if (o.validations!.every(x => x.decision === 'accord')) {
    autorisee(o)
    journal(o, `Autorisation accordée par ${par} (${v.nom}) — recrutement autorisé`, par)
  }
  else {
    journal(o, `Autorisation accordée par ${par} (${v.nom})`, par)
  }
}

/** Le superviseur peut forcer l'autorisation : elle est alors marquée « forcée ». */
export function forcerValidation(o: Offre) {
  for (const v of o.validations ?? []) {
    if (v.decision !== 'accord') {
      Object.assign(v, { decision: 'accord', par: db.organisme.superviseur, le: maintenant(), forcee: true })
    }
  }
  autorisee(o)
  journal(o, 'Autorisation forcée', db.organisme.superviseur)
}

/** Un champ du socle modifié après l'autorisation l'annule : l'offre repasse en brouillon, à redemander. */
export function annulerAutorisation(o: Offre, champs: string[]) {
  o.validationEtat = 'non_demandee'
  o.validations = undefined
  o.socleAutorise = undefined
  journal(o, `Autorisation annulée : ${champs.join(', ')} modifié${champs.length > 1 ? 's' : ''}`)
}

/** Autorisation requise par l'organisme et pas encore obtenue. */
export function validationManquante(o: Offre): boolean {
  return db.organisme.validationActive && o.validationEtat !== 'validee'
}

// --- Publication (toujours décidée par une personne qui a le droit « Publier ») ---

export function publier(o: Offre, diffusion: 'simple' | 'multi', partenaires: string[]) {
  // Pas de programmation : l'offre est mise en ligne le jour où on publie.
  o.dateDebut = aujourdhui()
  o.diffusion = diffusion
  o.canaux = [SUPPORT_MAITRE.id, ...(diffusion === 'multi' ? partenaires : [])]
  for (const id of o.canaux) {
    o.publications[id] = { etat: 'publiee', debut: dateLongue(o.dateDebut), fin: o.dateFin }
  }
  o.etat = 'publiee'
  o.publieeLe = maintenant()
  const noms = CANAUX_DIFFUSION.filter(c => o.canaux.includes(c.id)).map(c => c.nom).join(', ')
  journal(o, `Offre publiée du ${dateLongue(o.dateDebut)} au ${dateLongue(o.dateFin)} sur ${noms}`)
}

/** Prolonger : nouvelle date limite, sans nouvelle validation. */
export function prolonger(o: Offre, nouvelleFin: string) {
  const remiseEnLigne = o.etat === 'retiree'
  o.dateFin = nouvelleFin
  for (const p of Object.values(o.publications)) {
    if (p.etat === 'publiee' || remiseEnLigne) {
      p.etat = 'publiee'
      p.fin = nouvelleFin
    }
  }
  if (remiseEnLigne) {
    // En pause → En ligne : la remise en ligne garde la date de fin si elle n'est pas passée (Alice, 25/11/2026).
    o.etat = 'publiee'
    o.retireeLe = undefined
  }
  journal(o, remiseEnLigne ? `Offre remise en ligne jusqu'au ${dateLongue(nouvelleFin)}` : `Publication prolongée jusqu'au ${dateLongue(nouvelleFin)}`)
}

/** Retirer ne clôt pas le recrutement : les candidatures restent à traiter. */
export function retirer(o: Offre, mode: 'automatique' | 'manuel' | 'urgence' | 'pause') {
  for (const p of Object.values(o.publications)) {
    p.etat = 'arretee'
  }
  o.etat = 'retiree'
  o.retireeLe = maintenant()
  journal(o, { automatique: 'Retrait automatique à la date limite', manuel: 'Offre retirée', urgence: 'Offre retirée en urgence (avant un mois)', pause: 'Offre mise en pause' }[mode], mode === 'automatique' ? undefined : compte.nom)
}

export function arreterSupport(o: Offre, id: string) {
  const p = o.publications[id]
  if (p) {
    p.etat = 'arretee'
    journal(o, `Publication arrêtée : ${CANAUX_DIFFUSION.find(c => c.id === id)?.nom}`)
  }
}

/** Brouillon créé par erreur, supprimé définitivement (ticket #3017, Alice, 30/12/2026). */
export function supprimerOffre(o: Offre) {
  db.offres.splice(db.offres.indexOf(o), 1)
  sauvegarder()
}

export function archiverOffre(o: Offre) {
  for (const p of Object.values(o.publications)) {
    p.etat = 'arretee'
  }
  o.etat = 'archivee'
  o.archiveeLe = maintenant()
  journal(o, 'Offre archivée')
}

/** Simule le retrait automatique des offres dont la date limite est passée. */
export function retraitsAutomatiques() {
  for (const o of db.offres) {
    if (o.etat === 'publiee' && o.dateFin && joursRestants(o.dateFin) < 0) {
      retirer(o, 'automatique')
    }
  }
}
