import type { Meta, StoryObj } from '@storybook/vue3-vite'
import Compacte from './variants/compacte/Compacte.vue'

const meta: Meta = {
  title: 'Prototypes/Gabarit courriels',
  parameters: { layout: 'fullscreen' },
}

export default meta

type Story = StoryObj

export const VarianteB: Story = {
  name: 'B. Compacte',
  render: () => ({ components: { Compacte }, template: '<Compacte />' }),
}
