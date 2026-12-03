import type { Meta, StoryObj } from '@storybook/vue3-vite'
import ApercuCourriel from './shared/ApercuCourriel.vue'
import Compacte from './variants/compacte/Compacte.vue'
import { enteteCompacte } from './variants/compacte/entete'
import { enteteInstitutionnelle } from './variants/institutionnelle/entete'
import Institutionnelle from './variants/institutionnelle/Institutionnelle.vue'

const meta: Meta = {
  title: 'Prototypes/Gabarit courriels',
  parameters: { layout: 'fullscreen' },
}

export default meta

type Story = StoryObj

export const VarianteA: Story = {
  name: 'A. Institutionnelle',
  render: () => ({ components: { Institutionnelle }, template: '<Institutionnelle />' }),
}

export const VarianteB: Story = {
  name: 'B. Compacte',
  render: () => ({ components: { Compacte }, template: '<Compacte />' }),
}

export const CoteACote: Story = {
  name: 'A et B côte à côte',
  render: () => ({
    components: { ApercuCourriel },
    setup: () => ({
      entetes: [
        { titre: 'A. Institutionnelle', html: enteteInstitutionnelle },
        { titre: 'B. Compacte', html: enteteCompacte },
      ],
    }),
    template: '<ApercuCourriel :entetes="entetes" />',
  }),
}
