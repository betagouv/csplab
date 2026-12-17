import type { Meta, StoryObj } from '@storybook/vue3-vite'
import SuiviCandidatures from './variants/suivi/SuiviCandidatures.vue'

const meta = {
  title: 'Prototypes/Espace candidat/Écrans',
  component: SuiviCandidatures,
  parameters: {
    layout: 'fullscreen',
    viewport: {
      options: {
        telephone: { name: 'Téléphone (maquettes)', styles: { width: '390px', height: '844px' }, type: 'mobile' },
      },
    },
    docs: {
      description: {
        component: 'Espace candidat repris des maquettes Figma, sur ordinateur et téléphone. Voir NOTES.md.',
      },
    },
  },
} satisfies Meta<typeof SuiviCandidatures>

export default meta
type Story = StoryObj<typeof meta>

const telephone = { viewport: { value: 'telephone', isRotated: false } }

export const Suivi: Story = {
  name: 'Suivi des opportunités',
}

export const SuiviTelephone: Story = {
  name: 'Suivi des opportunités (téléphone)',
  globals: telephone,
}
