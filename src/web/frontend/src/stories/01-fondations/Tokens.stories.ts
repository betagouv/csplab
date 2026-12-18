import type { Meta, StoryObj } from '@storybook/vue3-vite'
import { BREAKPOINTS } from '@/styles/breakpoints'
import { PALETTE_COLORS, PALETTE_ROLES } from '@/styles/palette'
import { dsfrTokens } from './colors'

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

export const Couleurs: Story = {
  render: () => ({
    setup: () => ({ dsfrTokens }),
    template: `
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-12);">
        <section
          v-for="g in dsfrTokens"
          :key="g.name"
        >
          <h3 style="font-size: var(--csp-font-size-xl); margin-bottom: var(--csp-space-2);">
            {{ g.name }}
          </h3>
          <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(14rem, 1fr)); column-gap: var(--csp-space-12); row-gap: var(--csp-space-8); border-width: 1px; border-color: var(--border-default-grey); padding: var(--csp-space-6);">
            <div
              v-for="t in g.tokens"
              :key="t"
            >
              <template v-if="g.type === 'text'">
                <p
                  style="font-size: var(--csp-font-size-xl); font-weight: var(--csp-font-weight-medium);"
                  :style="{ color: 'var(--' + t + ')', background: t.match('inverted') ? '#333' : undefined }">
                  Lorem ipsum
                </p>
                <p style="color: var(--text-mention-grey);">
                  {{ t }}
                </p>
              </template>
              <template v-else-if="g.type === 'border'">
                <div
                  style="border-width: 2px; padding: var(--csp-space-2);"
                  :style="{ borderColor: 'var(--' + t + ')' }"
                  >
                  <p style="color: var(--text-mention-grey);">
                    {{ t }}
                  </p>
                </div>
              </template>
              <template v-else>
                <div style="display: flex; flex-direction: column; gap: var(--csp-space-2);">
                  <div style="display: flex; gap: var(--csp-space-2);">
                    <div
                      v-for="tok in new Array(g.interactive ? 3 : 1)
                        .fill(null)
                        .map((_, i) => {
                          return t + ['', '-hover', '-active'][i]
                        })"
                      :key="tok"
                      style="flex: 1; height: 3rem; border-width: 1px; border-color: var(--border-default-grey);"
                      :style="{ background: 'var(--' + tok + ')' }"
                    />
                  </div>
                  <div style="color: var(--text-mention-grey);">
                    <p>
                      {{ t }}
                    </p>
                    <template
                      v-if="g.interactive"
                    >
                      <p>
                        {{ t }}-hover
                      </p>
                      <p>
                        {{ t }}-active
                      </p>
                    </template>
                  </div>
                </div>
              </template>
            </div>
          </div>
        </section>
      </div>
    `,
  }),
}

export const Palette: Story = {
  render: () => ({
    setup: () => ({ colors: PALETTE_COLORS, roles: PALETTE_ROLES }),
    template: `
      <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(11rem, 1fr)); column-gap: var(--csp-space-8); row-gap: var(--csp-space-6);">
        <div
          v-for="color in colors"
          :key="color"
          style="display: flex; flex-direction: column; gap: var(--csp-space-2);"
        >
          <div style="display: flex; gap: var(--csp-space-1);">
            <div
              v-for="role in roles"
              :key="role"
              style="flex: 1; height: 2.5rem; border-width: 1px; border-color: var(--border-default-grey);"
              :style="{ background: 'var(--csp-palette-' + color + '-' + role + ')' }"
            />
          </div>
          <p style="color: var(--text-mention-grey);">
            --csp-palette-{{ color }}-{{ '{' + roles.join(',') + '}' }}
          </p>
        </div>
      </div>
    `,
  }),
}

export const Espacements: Story = {
  render: () => ({
    setup: () => ({ tokens: SPACING_TOKENS }),
    template: `
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-12);">
        <section>
          <h3 style="font-size: var(--csp-font-size-xl); margin-bottom: var(--csp-space-2);">Espacements</h3>
          <div style="display: flex; flex-direction: column; gap: var(--csp-space-3); border-width: 1px; padding: var(--csp-space-6); border-color: var(--border-default-grey);">
            <div
              v-for="t in tokens"
              :key="t"
              style="display: flex; align-items: center; gap: var(--csp-space-4);"
            >
              <code style="width: 13rem; font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">{{ t }}</code>
              <div
                style="height: 1.25rem; background: var(--background-action-high-blue-france); border-radius: 0.25rem;"
                :style="{ width: 'var(' + t + ')' }"
              />
            </div>
          </div>
        </section>
      </div>
    `,
  }),
}

export const Typographie: Story = {
  render: () => ({
    setup: () => ({ fontSizes: FONT_SIZE_TOKENS, fontWeights: FONT_WEIGHT_TOKENS, lineHeights: LINE_HEIGHT_TOKENS }),
    template: `
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-12);">
        <section>
          <h3 style="font-size: var(--csp-font-size-xl); margin-bottom: var(--csp-space-4);">Tailles</h3>
          <div style="display: flex; flex-direction: column; gap: var(--csp-space-4); border-width: 1px; padding: var(--csp-space-6); border-color: var(--border-default-grey);">
            <div
              v-for="t in fontSizes"
              :key="t.token"
              style="display: flex; align-items: baseline; gap: var(--csp-space-4); border-bottom-width: 1px; border-color: var(--border-default-grey); padding-bottom: var(--csp-space-2);"
            >
              <span
                style="min-width: 17.5rem; color: var(--text-title-grey);"
                :style="{ fontSize: 'var(' + t.token + ')' }"
              >
                {{ t.label }}
              </span>
              <code style="font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">{{ t.token }}</code>
            </div>
          </div>
        </section>

        <section>
          <h3 style="font-size: var(--csp-font-size-xl); margin-bottom: var(--csp-space-4);">Graisses</h3>
          <div style="display: flex; flex-direction: column; gap: var(--csp-space-4); border-width: 1px; padding: var(--csp-space-6); border-color: var(--border-default-grey);">
            <div
              v-for="t in fontWeights"
              :key="t.token"
              style="display: flex; align-items: baseline; gap: var(--csp-space-4); border-bottom-width: 1px; border-color: var(--border-default-grey); padding-bottom: var(--csp-space-2);"
            >
              <span
                style="min-width: 17.5rem; color: var(--text-title-grey); font-size: var(--csp-font-size-md);"
                :style="{ fontWeight: 'var(' + t.token + ')' }"
              >
                {{ t.label }}
              </span>
              <code style="font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">{{ t.token }}</code>
            </div>
          </div>
        </section>

        <section>
          <h3 style="font-size: var(--csp-font-size-xl); margin-bottom: var(--csp-space-4);">Hauteurs de ligne</h3>
          <div style="display: flex; flex-direction: column; gap: var(--csp-space-4); border-width: 1px; padding: var(--csp-space-6); border-color: var(--border-default-grey);">
            <div
              v-for="t in lineHeights"
              :key="t.token"
              style="display: flex; align-items: flex-start; gap: var(--csp-space-4); border-bottom-width: 1px; border-color: var(--border-default-grey); padding-bottom: var(--csp-space-2);"
            >
              <p
                style="min-width: 17.5rem; color: var(--text-title-grey); font-size: var(--csp-font-size-sm); margin: 0;"
                :style="{ lineHeight: 'var(' + t.token + ')' }"
              >
                {{ t.label }}<br>Texte exemple sur deux lignes<br>pour visualiser l'interligne
              </p>
              <code style="font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">{{ t.token }}</code>
            </div>
          </div>
        </section>
      </div>
    `,
  }),
}

export const Ombres: Story = {
  render: () => ({
    setup: () => ({ tokens: SHADOW_TOKENS }),
    template: `
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-12);">
        <section>
          <h3 style="font-size: var(--csp-font-size-xl); margin-bottom: var(--csp-space-4);">Ombres</h3>
          <div style="display: flex; gap: var(--csp-space-8); border-width: 1px; padding: var(--csp-space-8); background: var(--background-alt-grey); border-color: var(--border-default-grey);">
            <div
              v-for="t in tokens"
              :key="t"
              style="text-align: center;"
            >
              <div
                style="width: 10rem; height: 6.25rem; background: var(--background-default-grey); margin-bottom: var(--csp-space-3);"
                :style="{ boxShadow: 'var(' + t + ')' }"
              />
              <code style="font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">{{ t }}</code>
            </div>
          </div>
        </section>
      </div>
    `,
  }),
}

export const PointsDeRupture: Story = {
  name: 'Points de rupture',
  render: () => ({
    setup: () => ({ breakpoints: Object.entries(BREAKPOINTS) }),
    template: `
      <section>
        <h3 style="font-size: var(--csp-font-size-xl); margin-bottom: var(--csp-space-2);">Points de rupture</h3>
        <p style="margin-bottom: var(--csp-space-4); font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">
          Une seule échelle, alignée sur le DSFR, partagée par les styles SCSS (<code>@/styles/breakpoints</code>, mixins <code>from</code> et <code>below</code>),
          les composables (<code>useMediaQuery</code>) et les styles du parcours candidat.
        </p>
        <table style="font-size: var(--csp-font-size-sm);">
          <thead>
            <tr>
              <th style="text-align: left; padding-right: var(--csp-space-8); padding-bottom: var(--csp-space-2);">Nom</th>
              <th style="text-align: left; padding-right: var(--csp-space-8); padding-bottom: var(--csp-space-2);">Valeur</th>
              <th style="text-align: left; padding-bottom: var(--csp-space-2);">Pixels à 16px</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="[name, value] in breakpoints" :key="name">
              <td style="padding-right: var(--csp-space-8); padding-block: var(--csp-space-1);"><code>{{ name }}</code></td>
              <td style="padding-right: var(--csp-space-8); padding-block: var(--csp-space-1);"><code>{{ value }}</code></td>
              <td style="padding-block: var(--csp-space-1);">{{ parseFloat(value) * 16 }} px</td>
            </tr>
          </tbody>
        </table>
      </section>
    `,
  }),
}
