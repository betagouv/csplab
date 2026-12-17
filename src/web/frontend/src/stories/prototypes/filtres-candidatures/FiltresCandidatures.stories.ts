import type { StoryObj } from '@storybook/vue3-vite'
import { watchEffect } from 'vue'
import { reglages } from './filtres/filtres'
import AtsApp from './variants/mvp/AtsApp.vue'
import { reinitialiser } from './variants/mvp/store'
import { ETIQUETTES, oublierCandidatures } from './vraie-app/candidatures'

// Filtres sur les candidatures d'un recrutement (ticket betagouv/csplab#2824), isolés pour le ticket (Alice, 16/12/2026).
// Copie du proto « Clôture d'un recrutement ». Règles et points ouverts : NOTES.md.
const meta = {
  title: 'Prototypes/Filtres sur les candidatures',
  id: 'prototypes-filtres-candidatures',
  args: { affichage: 'compteur' as const },
  argTypes: {
    affichage: { name: 'Filtres actifs', control: 'inline-radio', options: ['compteur', 'tags'] },
  },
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
  },
}

export default meta
type Story = StoryObj<{ affichage: typeof reglages.affichage }>

function story(vue?: 'liste', filtres: typeof reglages.filtres = {}): Story['render'] {
  return args => ({
    components: { AtsApp },
    setup() {
      reglages.filtres = filtres
      watchEffect(() => {
        reglages.affichage = args.affichage
      })
      return { depart: { nom: 'recrutement', id: 'OFF-2026-0118', vue } }
    },
    template: '<AtsApp :depart="depart" />',
  })
}

export const Kanban: Story = { name: '1. Kanban', render: story() }
export const Liste: Story = { name: '2. Liste', render: story('liste') }

// Option « tags », ouverte avec deux filtres déjà appliqués pour la voir tout de suite.
const EXEMPLE: typeof reglages.filtres = { etiquettes: [ETIQUETTES[0]!.uuid, ETIQUETTES[1]!.uuid], date: '30' }
export const KanbanTags: Story = { name: '3. Kanban, filtres actifs en tags', args: { affichage: 'tags' }, render: story(undefined, EXEMPLE) }
export const ListeTags: Story = { name: '4. Liste, filtres actifs en tags', args: { affichage: 'tags' }, render: story('liste', EXEMPLE) }
