import type { Meta, StoryObj } from '@storybook/vue3-vite'
import CspFieldError from '@/components/base/CspFieldMessages/CspFieldError.vue'
import CspFieldMessages from '@/components/base/CspFieldMessages/CspFieldMessages.vue'

const meta = {
  title: 'Éléments/Génériques/CspFieldMessages',
  component: CspFieldMessages,
  tags: ['autodocs'],
  parameters: {
    docs: {
      description: {
        component: 'Zone de messages d\'un champ, que le champ désigne par `aria-describedby`. `CspFieldError` y affiche un message d\'erreur.',
      },
    },
  },
} satisfies Meta<typeof CspFieldMessages>

export default meta
type Story = StoryObj<typeof meta>

export const Default: Story = {
  args: {
    id: 'email-messages',
  },
  render: args => ({
    components: { CspFieldMessages, CspFieldError },
    setup() {
      return { args }
    },
    template: `
      <CspFieldMessages :id="args.id">
        <CspFieldError>Saisissez une adresse électronique valide.</CspFieldError>
      </CspFieldMessages>
    `,
  }),
}
