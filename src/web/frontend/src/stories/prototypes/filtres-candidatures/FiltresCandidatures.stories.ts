import type { StoryObj } from '@storybook/vue3-vite'
import { depart } from '../offre-sans-autorisation/filtres/filtres'
import AtsApp from './variants/mvp/AtsApp.vue'
import { reinitialiser } from './variants/mvp/store'
import { ETIQUETTES, oublierCandidatures } from './vraie-app/candidatures'

// Filtres sur les candidatures d'un recrutement (ticket betagouv/csplab#2824), isolés pour le ticket (Alice, 16/12/2026).
// Copie du proto « Clôture d'un recrutement ». Règles et points ouverts : NOTES.md.
const meta = {
  title: 'Prototypes/Filtres sur les candidatures',
  id: 'prototypes-filtres-candidatures',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Ticket betagouv/csplab#2824. Page d\'un recrutement, bouton « Filtres » : étapes, étiquettes, conversations '
          + 'non lues et date de candidature, les mêmes en kanban et en liste. Données fictives, remises à zéro à chaque ouverture.',
      },
    },
  },
  beforeEach: () => {
    reinitialiser()
    oublierCandidatures()
    depart.filtres = { etiquettes: [ETIQUETTES[0]!.uuid, ETIQUETTES[1]!.uuid], date: '30' }
    return () => {
      depart.filtres = {}
    }
  },
}

export default meta
type Story = StoryObj

function story(vue?: 'liste'): Story['render'] {
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart: { nom: 'recrutement', id: 'OFF-2026-0118', vue } }),
    template: '<AtsApp :depart="depart" />',
  })
}

// Ouvertes avec deux filtres déjà appliqués, pour voir les tags tout de suite.
export const Kanban: Story = { name: '1. Kanban', render: story() }
export const Liste: Story = { name: '2. Liste', render: story('liste') }
