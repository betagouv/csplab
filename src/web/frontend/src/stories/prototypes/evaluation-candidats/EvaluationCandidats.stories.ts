import type { StoryObj } from '@storybook/vue3-vite'
import AtsApp from './variants/mvp/AtsApp.vue'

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
          + '(fiche individuelle : présélection notée sur 15, puis entretien), et affichage « Grille » à côté de Kanban et Liste '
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

function story(chemin?: string, grille: 'affichage' | 'onglet' = 'affichage'): Story['render'] {
  const depart = { nom: 'recrutement', id: RECRUTEMENT, chemin }
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart, grille }),
    template: '<AtsApp :depart="depart" :grille="grille" />',
  })
}

export const Depart: Story = { name: '0. Point de départ — kanban des candidatures', render: story() }
export const Fiche: Story = { name: '1. Fiche d\'évaluation d\'un candidat (onglet du panneau)', render: story(`candidatures/${CANDIDATURE}/evaluation`) }
export const Grille: Story = { name: 'A1. Grille de synthèse — 3e affichage à côté de Kanban et Liste', render: story('grille') }
// A1 bis (Alice, 08/12/2026) : la grille monte au niveau des onglets du recrutement, le sélecteur reste Kanban / Liste.
export const GrilleOnglet: Story = { name: 'A1 bis. Grille de sélection — onglet du recrutement', render: story('selection', 'onglet') }
