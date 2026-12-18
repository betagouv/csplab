import type { ComponentPropsAndSlots, StoryObj } from '@storybook/vue3-vite'
import CspPageContainer from '@/components/layout/CspPageContainer/CspPageContainer.vue'

type CspPageContainerProps = ComponentPropsAndSlots<typeof CspPageContainer>

const meta = {
  title: 'Compositions/Génériques/CspPageContainer',
  component: CspPageContainer,
  tags: ['autodocs'],
  parameters: {
    layout: 'fullscreen',
    controls: {
      include: ['width', 'fill'],
    },
    docs: {
      description: {
        component: 'Conteneur de page, sert de référence aux container queries (`@container page`). Voir DDR-005.',
      },
    },
  },
  argTypes: {
    width: {
      control: { type: 'select' },
      options: ['reading', 'wide', 'large', 'full'],
      description: 'Largeur du contenu.',
      table: {
        type: {
          summary: '\'reading\' | \'wide\' | \'large\' | \'full\'',
        },
        defaultValue: {
          summary: '\'wide\'',
        },
      },
    },
  },
}

export default meta
type Story = StoryObj<CspPageContainerProps>

export const Widths: Story = {
  name: 'Largeurs',
  args: {
    width: 'reading',
  },
  render: (args: CspPageContainerProps) => ({
    components: { CspPageContainer },
    setup() {
      const widths = ['reading', 'wide', 'large', 'full'] as const
      return { args, widths }
    },
    template: `
      <div style="display: flex; flex-direction: column;">
        <CspPageContainer v-for="width in widths" :key="width" v-bind="args" :width="width">
          <div style="border-width: 1px; border-style: dashed; border-color: var(--border-default-grey); padding: var(--csp-space-4);">
            Contenu du conteneur (largeur : {{ width }})
          </div>
        </CspPageContainer>
      </div>
    `,
  }),
}
