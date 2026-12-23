import type { Meta, StoryObj } from '@storybook/vue3-vite'
import type { TokenGroup as ColorGroup } from './colors'
import type { CspColumnDef } from '@/components/base/CspDataTable/table'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import { BREAKPOINTS } from '@/styles/breakpoints'
import { PALETTE_COLORS, PALETTE_ROLES } from '@/styles/palette'
import { dsfrTokens } from './colors'
import TokenGroup from './TokenGroup.vue'
import TokenSample from './TokenSample.vue'

const meta = {
  title: 'Fondations/Tokens',
  parameters: {
    docs: {
      description: {
        component:
          'Catalogue visuel des tokens DSFR + extensions CSPLab.\n\n',
      },
    },
  },
} satisfies Meta

export default meta
type Story = StoryObj<typeof meta>

const SPACING_TOKENS = [
  '--csp-space-1',
  '--csp-space-2',
  '--csp-space-3',
  '--csp-space-4',
  '--csp-space-5',
  '--csp-space-6',
  '--csp-space-8',
  '--csp-space-10',
  '--csp-space-12',
  '--csp-space-16',
]

const FONT_SIZE_TOKENS = [
  { token: '--csp-font-size-xs', label: 'xs - caption' },
  { token: '--csp-font-size-sm', label: 'sm - meta / chip' },
  { token: '--csp-font-size-base', label: 'base - body' },
  { token: '--csp-font-size-md', label: 'md - body fort' },
  { token: '--csp-font-size-lg', label: 'lg - sous-titre' },
  { token: '--csp-font-size-xl', label: 'xl - titre section' },
  { token: '--csp-font-size-2xl', label: '2xl - titre page' },
]

const FONT_WEIGHT_TOKENS = [
  { token: '--csp-font-weight-regular', label: 'regular | 400' },
  { token: '--csp-font-weight-medium', label: 'medium | 500' },
  { token: '--csp-font-weight-bold', label: 'bold | 700' },
]

const LINE_HEIGHT_TOKENS = [
  { token: '--csp-line-height-tight', label: 'tight | 1.25' },
  { token: '--csp-line-height-base', label: 'base | 1.5' },
  { token: '--csp-line-height-relaxed', label: 'relaxed | 1.625' },
]

const SHADOW_TOKENS = ['--csp-raised-shadow', '--csp-raised-shadow-hover', '--csp-overlap-shadow', '--csp-lifted-shadow']

const COLOR_PROPERTIES = {
  text: 'color',
  background: 'background',
  border: 'border-color',
  artwork: 'background',
} satisfies Record<ColorGroup['type'], string>

const COLOR_GROUPS = dsfrTokens.map(({ name, type, interactive, tokens }) => ({
  name,
  property: COLOR_PROPERTIES[type],
  sample: type === 'text' ? 'Texte d\'exemple' : '',
  tokens: tokens.flatMap(token => (interactive ? ['', '-hover', '-active'] : ['']).map(state => `--${token}${state}`)),
}))

const PALETTE_GROUPS = PALETTE_COLORS.map(color => ({
  color,
  tokens: PALETTE_ROLES.map(role => `--csp-palette-${color}-${role}`),
}))

interface BreakpointRow {
  name: string
  value: string
}

const BREAKPOINT_ROWS: BreakpointRow[] = Object.entries(BREAKPOINTS).map(([name, value]) => ({ name, value }))

const BREAKPOINT_COLUMNS: CspColumnDef<BreakpointRow>[] = [
  { id: 'name', header: 'Nom', accessor: row => row.name },
  { id: 'value', header: 'Valeur', accessor: row => row.value },
  { id: 'pixels', header: 'Pixels à 16px', accessor: row => `${Number.parseFloat(row.value) * 16} px` },
]

export const Couleurs: Story = {
  render: () => ({
    components: { TokenGroup, TokenSample },
    setup: () => ({ groups: COLOR_GROUPS }),
    template: `
      <StoryExamples>
        <TokenGroup v-for="group in groups" :key="group.name" :title="group.name">
          <TokenSample v-for="token in group.tokens" :key="token" :token="token" :property="group.property">{{ group.sample }}</TokenSample>
        </TokenGroup>
      </StoryExamples>
    `,
  }),
}

export const Palette: Story = {
  render: () => ({
    components: { TokenGroup, TokenSample },
    setup: () => ({ groups: PALETTE_GROUPS }),
    template: `
      <StoryExamples>
        <TokenGroup v-for="group in groups" :key="group.color" :title="group.color">
          <TokenSample v-for="token in group.tokens" :key="token" :token="token" property="background" />
        </TokenGroup>
      </StoryExamples>
    `,
  }),
}

export const Espacements: Story = {
  render: () => ({
    components: { TokenGroup, TokenSample },
    setup: () => ({ tokens: SPACING_TOKENS }),
    template: `
      <TokenGroup title="Espacements">
        <TokenSample v-for="token in tokens" :key="token" :token="token" property="width" />
      </TokenGroup>
    `,
  }),
}

export const Typographie: Story = {
  render: () => ({
    components: { TokenGroup, TokenSample },
    setup: () => ({ fontSizes: FONT_SIZE_TOKENS, fontWeights: FONT_WEIGHT_TOKENS, lineHeights: LINE_HEIGHT_TOKENS }),
    template: `
      <StoryExamples>
        <TokenGroup title="Tailles">
          <TokenSample v-for="{ token, label } in fontSizes" :key="token" :token="token" property="font-size">{{ label }}</TokenSample>
        </TokenGroup>
        <TokenGroup title="Graisses">
          <TokenSample v-for="{ token, label } in fontWeights" :key="token" :token="token" property="font-weight">{{ label }}</TokenSample>
        </TokenGroup>
        <TokenGroup title="Hauteurs de ligne">
          <TokenSample v-for="{ token, label } in lineHeights" :key="token" :token="token" property="line-height">
            {{ label }}<br>Texte exemple sur deux lignes<br>pour visualiser l'interligne
          </TokenSample>
        </TokenGroup>
      </StoryExamples>
    `,
  }),
}

export const Ombres: Story = {
  render: () => ({
    components: { TokenGroup, TokenSample },
    setup: () => ({ tokens: SHADOW_TOKENS }),
    template: `
      <TokenGroup title="Ombres">
        <TokenSample v-for="token in tokens" :key="token" :token="token" property="box-shadow" />
      </TokenGroup>
    `,
  }),
}

export const PointsDeRupture: Story = {
  name: 'Points de rupture',
  render: () => ({
    components: { CspDataTable },
    setup: () => ({ rows: BREAKPOINT_ROWS, columns: BREAKPOINT_COLUMNS }),
    template: `
      <StoryExamples>
        <p>
          Une seule échelle, alignée sur le DSFR, partagée par les styles SCSS (<code>@/styles/breakpoints</code>, mixins <code>from</code> et <code>below</code>),
          les composables (<code>useMediaQuery</code>) et les styles du parcours candidat.
        </p>
        <CspDataTable
          :rows="rows"
          :columns="columns"
          :row-key="row => row.name"
          caption="Points de rupture"
        />
      </StoryExamples>
    `,
  }),
}
