import type { ComponentPropsAndSlots, StoryObj } from '@storybook/vue3-vite'
import CspLabel from '@/components/base/CspLabel/CspLabel.vue'
import { PALETTE_COLORS } from '@/styles/palette'

type CspLabelProps = ComponentPropsAndSlots<typeof CspLabel>

const meta = {
  title: 'Éléments/Génériques/CspLabel',
  component: CspLabel,
  tags: ['autodocs'],
  parameters: {
    controls: {
      include: ['label', 'color', 'size', 'bordered', 'outlined', 'dot', 'clickable', 'dismissLabel'],
    },
    docs: {
      description: {
        component: 'Étiquette de catégorie : fond teinté, texte et pastille d\'une couleur de la palette. Le libellé porte l\'information, la couleur aide au repérage.',
      },
    },
  },
  argTypes: {
    label: {
      control: { type: 'text' },
      description: 'Libellé de l\'étiquette.',
      table: { type: { summary: 'string' } },
    },
    color: {
      control: { type: 'select' },
      options: [...PALETTE_COLORS],
      description: 'Couleur de la palette.',
      table: { type: { summary: 'PaletteColor' }, defaultValue: { summary: 'grey' } },
    },
    size: {
      control: { type: 'radio' },
      options: ['sm', 'md'] satisfies NonNullable<CspLabelProps['size']>[],
      description: 'Taille de l\'étiquette.',
      table: { type: { summary: 'sm | md' }, defaultValue: { summary: 'sm' } },
    },
    bordered: {
      control: { type: 'boolean' },
      description: 'Filet de 1 px, de la couleur de la pastille à 26 % d\'opacité.',
      table: { type: { summary: 'boolean' }, defaultValue: { summary: 'true' } },
    },
    outlined: {
      control: { type: 'boolean' },
      description: 'Fond transparent et filet gris, sans la couleur de la palette.',
      table: { type: { summary: 'boolean' }, defaultValue: { summary: 'false' } },
    },
    dot: {
      control: { type: 'boolean' },
      description: 'Pastille de couleur devant le libellé.',
      table: { type: { summary: 'boolean' }, defaultValue: { summary: 'true' } },
    },
    clickable: {
      control: { type: 'boolean' },
      description: 'Affiche l\'étiquette comme un bouton, avec ses états de survol, d\'appui et de focus. Quand le libellé seul ne décrit pas l\'action, on donne le nom accessible par `aria-label`.',
      table: { type: { summary: 'boolean' }, defaultValue: { summary: 'false' } },
    },
    dismissLabel: {
      control: { type: 'text' },
      description: 'Ajoute une croix après le libellé, qui émet `dismiss`. La valeur est le nom accessible de la croix.',
      table: { type: { summary: 'string' } },
    },
  },
  args: {
    label: 'Libellé',
    color: 'blue',
    size: 'sm',
    bordered: true,
    outlined: false,
    dot: true,
    clickable: false,
  },
}

export default meta
type Story = StoryObj<typeof meta>

export const Default: Story = {
  name: 'Par défaut',
}

export const Palette: Story = {
  name: 'Couleurs, avec et sans filet',
  render: () => ({
    components: { CspLabel },
    setup() {
      return { colors: PALETTE_COLORS, sizes: ['sm', 'md'] }
    },
    template: `
      <StoryExamples>
        <template v-for="size in sizes" :key="size">
          <StoryExample v-for="bordered in [true, false]" :key="String(bordered)" :label="size + (bordered ? ', avec filet' : ', sans filet')">
            <StoryExamples direction="row">
              <CspLabel v-for="color in colors" :key="color" :label="color" :color="color" :size="size" :bordered="bordered" />
            </StoryExamples>
          </StoryExample>
        </template>
      </StoryExamples>
    `,
  }),
  parameters: { controls: { disable: true } },
}

export const Dismissible: Story = {
  name: 'Avec une croix',
  args: {
    clickable: true,
    dismissLabel: 'Retirer Libellé',
  },
}
