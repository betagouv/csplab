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
  argTypes: {
    option: {
      control: 'radio',
      options: ['liste-unique', 'messages-en-tete'],
      description: 'A : offres sauvegardées et candidatures ensemble. B : candidatures seules, nouveaux messages en premier.',
    },
  },
} satisfies Meta<typeof SuiviCandidatures>

export default meta
type Story = StoryObj<typeof meta>

const telephone = { viewport: { value: 'telephone', isRotated: false } }

export const SuiviA: Story = {
  name: 'Suivi A — Tout au même endroit',
  args: { option: 'liste-unique' },
}

export const SuiviATelephone: Story = {
  name: 'Suivi A — Tout au même endroit (téléphone)',
  args: { option: 'liste-unique' },
  globals: telephone,
}

export const SuiviB: Story = {
  name: 'Suivi B — Nouveaux messages en premier',
  args: { option: 'messages-en-tete' },
}

export const SuiviBTelephone: Story = {
  name: 'Suivi B — Nouveaux messages en premier (téléphone)',
  args: { option: 'messages-en-tete' },
  globals: telephone,
}
