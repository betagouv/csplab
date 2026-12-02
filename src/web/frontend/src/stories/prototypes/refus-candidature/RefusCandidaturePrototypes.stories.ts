import type { Meta, StoryObj } from '@storybook/vue3-vite'
import Messagerie from './variants/messagerie/Messagerie.vue'
import Tiroir from './variants/tiroir/Tiroir.vue'

// Refus de candidature (Alice, 02/12/2026), d'après les retours des testeurs : on ne sait pas ce qui part au candidat
// (5 organismes sur 7). Deux variantes à comparer ; dans les deux, le motif reste interne et rien ne part sans action
// du recruteur. Hypothèses et manques : NOTES.md.
const meta = {
  title: 'Prototypes/Refus de candidature',
  id: 'prototypes-refus-candidature',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Cliquer sur « Refuser » au survol d\'une carte, ou cocher plusieurs cartes puis « Refuser la sélection ».',
      },
    },
  },
} satisfies Meta

export default meta
type Story = StoryObj<typeof meta>

export const TiroirCoteACote: Story = {
  name: 'B. Tiroir côte à côte — motif, message et aperçu',
  render: () => ({ components: { Tiroir }, template: '<Tiroir />' }),
}

export const RefuserPuisEcrire: Story = {
  name: 'C. Refuser, puis écrire dans la messagerie',
  render: () => ({ components: { Messagerie }, template: '<Messagerie />' }),
}
