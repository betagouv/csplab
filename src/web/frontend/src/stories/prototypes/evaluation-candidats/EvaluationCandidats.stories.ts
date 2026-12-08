import type { StoryObj } from '@storybook/vue3-vite'
import { rouvrirClassement, validerClassementDemo } from './data/evaluations'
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
export const RappelTexte: Story = { name: '0 ter. Kanban — rappel en texte gris sur la ligne de la date', render: story(), beforeEach: () => {
  styleRappel.value = 'discret'
  return () => {
    styleRappel.value = 'coin'
  }
} }
export const Fiche: Story = { name: '1. Fiche d\'évaluation d\'un candidat (onglet du panneau)', render: story(`candidatures/${CANDIDATURE}/evaluation`) }
// Sections repliables, d'après l'accordéon du DSFR (Alice, 08/12/2026), à comparer avec la fiche en sections titrées.
export const FicheAccordeon: Story = {
  name: '1 bis. Fiche d\'évaluation en accordéon',
  render: story(`candidatures/${CANDIDATURE}/evaluation`),
  beforeEach: () => {
    styleFiche.value = 'accordeon'
    return () => {
      styleFiche.value = 'sections'
    }
  },
}
// A1 bis (Alice, 08/12/2026) : la grille est un onglet du recrutement, le sélecteur reste Kanban / Liste. A1 (la grille
// en 3e affichage dans le sélecteur) est écartée : « la version dans le menu fonctionne beaucoup mieux ».
export const GrilleOnglet: Story = {
  name: 'A1 bis. Grille de sélection — onglet du recrutement',
  render: story('selection'),
  beforeEach: () => rouvrirClassement(uuidDe(RECRUTEMENT)),
}
// Classement validé à deux rangs (Alice, 08/12/2026) : rang des notes et rang final ; Léa Nicolas, prioritaire
// (rapprochement de conjoint), remontée de la 4e à la 2e place avec le motif « Priorité légale de mutation ».
export const ClassementValide: Story = {
  name: 'A1 ter. Classement validé — rang des notes et rang final',
  render: story('selection'),
  beforeEach: () => validerClassementDemo(uuidDe(RECRUTEMENT), RECRUTEMENT.replace(/\D/g, '').slice(-8)),
}
export const KanbanValide: Story = {
  name: 'A1 ter bis. Kanban après validation — rang final sur les cartes',
  render: story(),
  beforeEach: () => validerClassementDemo(uuidDe(RECRUTEMENT), RECRUTEMENT.replace(/\D/g, '').slice(-8)),
}
