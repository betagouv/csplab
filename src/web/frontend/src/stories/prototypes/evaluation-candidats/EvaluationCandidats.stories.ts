import type { StoryObj } from '@storybook/vue3-vite'
import { classementDemo, rouvrirClassement } from './data/evaluations'
import { roleGrille } from './shared/role'
import { styleFiche } from './shared/styleFiche'
import { styleRappel } from './shared/styleRappel'
import AtsApp from './variants/mvp/AtsApp.vue'
import { uuidDe } from './vraie-app/donnees'

// Évaluation et classement des candidats d'un recrutement (Alice, 08/12/2026), d'après la grille de sélection et
// d'entretien du ministère de la Culture. Copie du proto « Offres sans autorisation (MVP) », qui reste inchangé à côté.
// Hypothèses et manques du design system : NOTES.md.
const meta = {
  title: 'Prototypes/Évaluation des candidats',
  id: 'prototypes-evaluation-candidats',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Recrutement « Gestionnaire de paie » en cours. Onglet « Évaluation » dans le panneau d\'une candidature '
          + '(fiche individuelle : présélection notée sur 15, puis entretien), et onglet « Grille de sélection » du recrutement '
          + '(grille de synthèse, classement par total, validation du classement).',
      },
    },
  },
}

export default meta
type Story = StoryObj

const RECRUTEMENT = 'OFF-2026-0131'
/** Candidature de démonstration, à l'étape Entretien, entretien passé. */
const CANDIDATURE = 'ca0d0000-0000-4000-8000-202601310004'

function story(chemin?: string): Story['render'] {
  const depart = { nom: 'recrutement', id: RECRUTEMENT, chemin }
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart }),
    template: '<AtsApp :depart="depart" />',
  })
}

// Rappel du classement sur les cartes, avec des étiquettes (Alice, 08/12/2026 : « trop de tags et de badges ») : le
// rang seul en haut à droite (« coin »), retenu par Alice, est la version de toutes les autres stories ; « pastilles »
// et « texte sur la ligne de la date » gardées pour comparer.
export const Depart: Story = { name: '0. Kanban — rang discret en haut à droite (retenu)', render: story(), beforeEach: () => {
  styleRappel.value = 'coin'
} }
export const RappelPastilles: Story = { name: '0 bis. Kanban — rappel en pastilles de couleur (1re version)', render: story(), beforeEach: () => {
  styleRappel.value = 'pastilles'
  return () => {
    styleRappel.value = 'coin'
  }
} }
export const RappelPouce: Story = { name: '0 quater. Kanban — rang en haut à droite avec le pouce de l\'avis général (essai)', render: story(), beforeEach: () => {
  styleRappel.value = 'coin-pouce'
  return () => {
    styleRappel.value = 'coin'
  }
} }
export const RappelTexte: Story = { name: '0 ter. Kanban — rappel en texte gris sur la ligne de la date', render: story(), beforeEach: () => {
  styleRappel.value = 'discret'
  return () => {
    styleRappel.value = 'coin'
  }
} }
export const Fiche: Story = { name: '1. Fiche d\'évaluation d\'un candidat (onglet du panneau)', render: story(`candidatures/${CANDIDATURE}/evaluation`) }
// Sections repliables, d'après l'accordéon du DSFR (Alice, 08/12/2026), à comparer avec la fiche en sections titrées.
export const FicheAccordeon: Story = {
  name: '1 bis. Fiche d\'évaluation en accordéon (non retenu)',
  render: story(`candidatures/${CANDIDATURE}/evaluation`),
  beforeEach: () => {
    styleFiche.value = 'accordeon'
    return () => {
      styleFiche.value = 'sections'
    }
  },
}
const SUFFIXE = RECRUTEMENT.replace(/\D/g, '').slice(-8)
/** Prépare l'étape du circuit et le rôle de la démo ; remet l'équipe de recrutement en sortant. */
function circuit(etat: Parameters<typeof classementDemo>[2] | null, role: typeof roleGrille.value = 'equipe') {
  return () => {
    if (etat) {
      classementDemo(uuidDe(RECRUTEMENT), SUFFIXE, etat)
    }
    else {
      rouvrirClassement(uuidDe(RECRUTEMENT))
    }
    roleGrille.value = role
    return () => {
      roleGrille.value = 'equipe'
    }
  }
}

// A1 bis (Alice, 08/12/2026) : la grille est un onglet du recrutement, le sélecteur reste Kanban / Liste. A1 (la grille
// en 3e affichage dans le sélecteur) est écartée : « la version dans le menu fonctionne beaucoup mieux ».
export const GrilleOnglet: Story = {
  name: 'A1 bis. Grille de sélection — remplie par l\'équipe',
  render: story('selection'),
  beforeEach: circuit(null),
}
// Circuit de validation (Alice, 08/12/2026) : l'équipe envoie son classement ; la personne qui valide (lecture seule)
// valide ou demande un changement d'ordre. Démo : Léa Nicolas (rapprochement de conjoint) remontée de la 4e à la 2e place.
export const CircuitAVerifier: Story = {
  name: 'A2. Circuit — classement à vérifier (personne qui valide)',
  render: story('selection'),
  beforeEach: circuit('en_verification', 'valideur'),
}
export const CircuitARevoir: Story = {
  name: 'A2 bis. Circuit — changement d\'ordre demandé (équipe)',
  render: story('selection'),
  beforeEach: circuit('a_revoir'),
}
export const ClassementValide: Story = {
  name: 'A2 ter. Circuit — classement validé, rang des notes et rang final',
  render: story('selection'),
  beforeEach: circuit('valide'),
}
export const KanbanValide: Story = {
  name: 'A2 quater. Kanban après validation — rang final sur les cartes',
  render: story(),
  beforeEach: circuit('valide'),
}
