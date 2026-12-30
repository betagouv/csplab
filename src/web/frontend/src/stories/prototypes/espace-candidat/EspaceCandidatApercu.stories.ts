import type { Meta, StoryObj } from '@storybook/vue3-vite'
import BasculeAppareil from './variants/BasculeAppareil.vue'

// Bascule ordinateur / téléphone (demande d'Alice, 30/12/2026), en tête du prototype.
const meta = {
  title: 'Prototypes/Espace candidat/Aperçu ordinateur et téléphone',
  component: BasculeAppareil,
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Passer de l\'ordinateur au téléphone d\'un clic, sur n\'importe quel écran du prototype.',
      },
    },
  },
  argTypes: {
    appareil: { control: false },
  },
} satisfies Meta<typeof BasculeAppareil>

export default meta
type Story = StoryObj<typeof meta>

export const Bascule: Story = {
  name: 'Ordinateur ou téléphone',
}
