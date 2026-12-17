import type { StoryObj } from '@storybook/vue3-vite'
import AtsApp from './variants/mvp/AtsApp.vue'
import { reinitialiser } from './variants/mvp/store'
import { oublierCandidatures } from './vraie-app/candidatures'

// Clôture d'un recrutement (ticket betagouv/csplab#2455), isolée pour le ticket (Alice, 16/12/2026). Copie du proto
// « Offres sans autorisation (MVP) », qui reste inchangé à côté. Règles et points ouverts : NOTES.md.
const meta = {
  title: 'Prototypes/Clôture d\'un recrutement',
  id: 'prototypes-cloture-recrutement',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Ticket betagouv/csplab#2455. Sur la page d\'un recrutement en cours, menu « … » puis « Clore le recrutement » : '
          + 'fenêtre de confirmation avec le bilan des candidatures, puis recrutement terminé. Le menu « … » permet ensuite de le rouvrir. '
          + 'Données fictives, remises à zéro à chaque ouverture.',
      },
    },
  },
  // Toujours avant la clôture, même après avoir clos le recrutement dans une autre story.
  beforeEach: () => {
    reinitialiser()
    oublierCandidatures()
  },
}

export default meta
type Story = StoryObj

function story(id: string): Story['render'] {
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart: { nom: 'recrutement', id } }),
    template: '<AtsApp :depart="depart" />',
  })
}

export const AvecRetenu: Story = { name: '1. Un candidat est retenu', render: story('OFF-2026-0131') }
export const SansRetenu: Story = { name: '2. Personne n\'est retenu, publication terminée', render: story('OFF-2026-0122') }
export const Recrutements: Story = {
  name: '3. Liste des recrutements, onglet Recrutements terminés',
  render: () => ({
    components: { AtsApp },
    setup: () => ({ depart: { nom: 'recrutements' } }),
    template: '<AtsApp :depart="depart" />',
  }),
}
