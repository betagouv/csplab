import type { StoryObj } from '@storybook/vue3-vite'
import type { CspTagSize, CspTagTone, CspTagVariant } from '@/components/base/CspTag/tag'
import { ref } from 'vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import CspTagGroup from '@/components/base/CspTag/CspTagGroup.vue'

interface CspTagProps {
  label?: string
  variant?: CspTagVariant
  size?: CspTagSize
  icon?: string
  pressed?: boolean
  disabled?: boolean
  href?: string
  value?: string | number
  tone?: CspTagTone
  dismissLabel?: string
}

const meta = {
  title: 'Éléments/Génériques/CspTag',
  component: CspTag,
  tags: ['autodocs'],
  parameters: {
    controls: {
      include: ['label', 'variant', 'size', 'icon', 'pressed', 'disabled', 'href', 'value', 'tone', 'dismissLabel'],
    },
    docs: {
      description: {
        component: `Étiquette générique. Sert à **catégoriser ou filtrer** les contenus (à ne pas confondre avec \`CspBadge\` qui signale un état).

Construit sur les primitives [reka-ui](https://reka-ui.com) :
- \`static\` et \`clickable\` reposent sur le composant \`Primitive\` de reka et sont polymorphes via \`as\` / \`asChild\` ;
- \`dismissible\` est toujours un \`<button>\` ;
- \`selectable\` repose sur le composant reka \`Toggle\` rendu seul, ou sur \`ToggleGroupItem\` lorsqu'il est placé dans un \`CspTagGroup\`.
`,
      },
    },
  },
  argTypes: {
    label: {
      control: { type: 'text' },
      description: 'Libellé du tag (cas simple). Pour un contenu riche, utiliser le slot par défaut.',
      table: { type: { summary: 'string' } },
    },
    variant: {
      control: { type: 'radio' },
      options: ['static', 'clickable', 'selectable', 'dismissible'] satisfies CspTagVariant[],
      description: 'Mode d\'interaction du tag.',
      table: {
        type: { summary: 'static | clickable | selectable | dismissible' },
        defaultValue: { summary: 'static' },
      },
    },
    size: {
      control: { type: 'radio' },
      options: ['sm', 'md', 'lg'] satisfies CspTagSize[],
      description: 'Taille du tag. Héritée du `CspTagGroup` si non précisée.',
      table: {
        type: { summary: 'sm | md | lg' },
        defaultValue: { summary: 'md' },
      },
    },
    icon: {
      control: { type: 'text' },
      description: 'Icône Iconify affichée à gauche. Non disponible sur `dismissible` (croix exclusive).',
      table: { type: { summary: 'string' } },
    },
    pressed: {
      control: { type: 'boolean' },
      description: 'État activé du tag `selectable` autonome. Lier avec `v-model:pressed`.',
      table: {
        type: { summary: 'boolean' },
        defaultValue: { summary: 'false' },
      },
    },
    disabled: {
      control: { type: 'boolean' },
      description: 'Désactive les variantes interactives. Héritée du `CspTagGroup`.',
      table: {
        type: { summary: 'boolean' },
        defaultValue: { summary: 'false' },
      },
    },
    href: {
      control: { type: 'text' },
      description: 'URL cible pour la variante `clickable`. Rend un `<a>` si fourni, sinon un `<button>`.',
      table: { type: { summary: 'string' } },
    },
    value: {
      control: { type: 'text' },
      description: 'Identifiant d\'un tag `selectable` au sein d\'un `CspTagGroup`.',
      table: { type: { summary: 'string | number' } },
    },
    tone: {
      control: { type: 'radio' },
      options: ['accent', 'neutral'] satisfies CspTagTone[],
      description: 'Couleur du tag supprimable (`dismissible`) : bleue avec `accent`, grise avec `neutral`.',
      table: { type: { summary: 'accent | neutral' }, defaultValue: { summary: 'accent' } },
    },
    dismissLabel: {
      control: { type: 'text' },
      description: 'Label accessible du bouton de suppression (`dismissible`). Par défaut : `Retirer le filtre {label}`.',
      table: { type: { summary: 'string' } },
    },
    as: { control: false, table: { disable: true } },
    asChild: { control: false, table: { disable: true } },
    class: { control: false, table: { disable: true } },
    style: { control: false, table: { disable: true } },
    key: { control: false, table: { disable: true } },
    ref: { control: false, table: { disable: true } },
    ref_for: { control: false, table: { disable: true } },
    ref_key: { control: false, table: { disable: true } },
  },
  args: {
    label: 'Libellé',
    variant: 'static',
    size: 'md',
    pressed: false,
    disabled: false,
  },
  render: (args: CspTagProps) => ({
    components: { CspTag },
    setup() {
      const pressed = ref(Boolean(args.pressed))
      return { args, pressed }
    },
    template: `
      <CspTag
        v-bind="args"
        v-model:pressed="pressed"
        @dismiss="() => {}"
      />
    `,
  }),
}

export default meta
type Story = StoryObj<CspTagProps>

const SIZES = ['sm', 'md', 'lg'] as const

export const Default: Story = {
  name: 'Par défaut',
}

export const Variants: Story = {
  name: 'Variantes',
  render: () => ({
    components: { CspTag },
    setup() {
      const pressed = ref(false)
      const dismissed = ref(false)
      return { pressed, dismissed }
    },
    template: `
      <StoryExamples>
        <StoryExample label="static (étiquette)">
          <CspTag label="Catégorie" variant="static" />
        </StoryExample>
        <StoryExample label="clickable (lien)">
          <CspTag label="Voir tout" variant="clickable" href="#" />
        </StoryExample>
        <StoryExample :label="'selectable (filtre à bascule / ' + (pressed ? 'actif' : 'inactif') + ')'">
          <CspTag label="Filtre A" variant="selectable" v-model:pressed="pressed" />
        </StoryExample>
        <StoryExample label="dismissible : filtre actif à retirer">
          <CspTag v-if="!dismissed" label="Filtre actif" variant="dismissible" @dismiss="dismissed = true" />
          <span v-else>retiré</span>
        </StoryExample>
      </StoryExamples>
    `,
  }),
  parameters: { controls: { disable: true } },
}

export const WithIcon: Story = {
  name: 'Avec icône',
  render: () => ({
    components: { CspTag },
    template: `
      <StoryExamples direction="row">
        <CspTag label="Étiquette" variant="static" icon="ri:bookmark-line" />
        <CspTag label="Lien" variant="clickable" icon="ri:external-link-line" href="#" />
        <CspTag label="Filtre" variant="selectable" icon="ri:filter-line" />
      </StoryExamples>
    `,
  }),
  parameters: { controls: { disable: true } },
}

export const Sizes: Story = {
  name: 'Tailles',
  render: () => ({
    components: { CspTag },
    setup() {
      return { sizes: SIZES }
    },
    template: `
      <StoryExamples>
        <StoryExample v-for="s in sizes" :key="s" :label="s">
          <StoryExamples direction="row">
            <CspTag :label="'Étiquette ' + s" :size="s" variant="static" />
            <CspTag :label="'Lien ' + s" :size="s" variant="clickable" href="#" />
            <CspTag :label="'Filtre ' + s" :size="s" variant="selectable" />
            <CspTag :label="'Sélectionné ' + s" :size="s" variant="selectable" :pressed="true" />
            <CspTag :label="'Actif ' + s" :size="s" variant="dismissible" />
          </StoryExamples>
        </StoryExample>
      </StoryExamples>
    `,
  }),
  parameters: { controls: { disable: true } },
}

export const Selectable: Story = {
  name: 'Sélectionnable (autonome)',
  render: () => ({
    components: { CspTag },
    setup() {
      const a = ref(false)
      const b = ref(true)
      const c = ref(false)
      return { a, b, c }
    },
    template: `
      <StoryExample label="Étiquettes autonomes">
        <StoryExamples direction="row">
          <CspTag label="Design" variant="selectable" v-model:pressed="a" />
          <CspTag label="Développement" variant="selectable" v-model:pressed="b" />
          <CspTag label="Produit" variant="selectable" v-model:pressed="c" />
        </StoryExamples>
      </StoryExample>
    `,
  }),
  parameters: {
    controls: { disable: true },
    docs: {
      description: {
        story: 'Chaque étiquette `selectable` porte son propre état par `v-model:pressed`.',
      },
    },
  },
}

export const SelectableGroup: Story = {
  name: 'Sélectionnable (groupe)',
  render: () => ({
    components: { CspTag, CspTagGroup },
    setup() {
      const single = ref<string>('dev')
      const multiple = ref<string[]>(['design', 'data'])
      const domains = [
        { value: 'design', label: 'Design' },
        { value: 'dev', label: 'Développement' },
        { value: 'produit', label: 'Produit' },
        { value: 'data', label: 'Data' },
      ]
      return { single, multiple, domains }
    },
    template: `
      <StoryExamples>
        <StoryExample label="Groupe multiple">
          <CspTagGroup v-model="multiple" type="multiple">
            <CspTag
              v-for="d in domains"
              :key="d.value"
              :value="d.value"
              :label="d.label"
              variant="selectable"
            />
          </CspTagGroup>
        </StoryExample>
        <StoryExample label="Groupe single">
          <CspTagGroup v-model="single" type="single">
            <CspTag
              v-for="d in domains"
              :key="d.value"
              :value="d.value"
              :label="d.label"
              variant="selectable"
            />
          </CspTagGroup>
        </StoryExample>
      </StoryExamples>
    `,
  }),
  parameters: {
    controls: { disable: true },
    docs: {
      description: {
        story: 'Dans un `CspTagGroup`, les flèches directionnelles déplacent le focus d’une étiquette à l’autre.',
      },
    },
  },
}

export const Dismissible: Story = {
  name: 'Supprimable',
  render: () => ({
    components: { CspTag },
    setup() {
      const active = ref(['Accessibilité', 'Vue', 'TypeScript'])
      return { active }
    },
    template: `
      <StoryExample label="Filtres actifs">
        <StoryExamples direction="row">
          <CspTag
            v-for="label in active"
            :key="label"
            :label="label"
            variant="dismissible"
            @dismiss="active = active.filter(l => l !== label)"
          />
          <span v-if="active.length === 0">Aucun filtre actif</span>
        </StoryExamples>
      </StoryExample>
    `,
  }),
  parameters: { controls: { disable: true } },
}

export const States: Story = {
  name: 'États',
  render: () => ({
    components: { CspTag },
    template: `
      <StoryExamples>
        <StoryExample label="Normal">
          <StoryExamples direction="row">
            <CspTag label="Clickable" variant="clickable" href="#" />
            <CspTag label="Sélectionnable" variant="selectable" />
            <CspTag label="Sélectionné" variant="selectable" :pressed="true" />
            <CspTag label="Actif" variant="dismissible" />
            <CspTag label="Actif, ton neutre" variant="dismissible" tone="neutral" />
          </StoryExamples>
        </StoryExample>
        <StoryExample label="Désactivé">
          <StoryExamples direction="row">
            <CspTag label="Clickable" variant="clickable" :disabled="true" />
            <CspTag label="Sélectionnable" variant="selectable" :disabled="true" />
            <CspTag label="Sélectionné" variant="selectable" :pressed="true" :disabled="true" />
            <CspTag label="Supprimable" variant="dismissible" :disabled="true" />
          </StoryExamples>
        </StoryExample>
      </StoryExamples>
    `,
  }),
  parameters: { controls: { disable: true } },
}
