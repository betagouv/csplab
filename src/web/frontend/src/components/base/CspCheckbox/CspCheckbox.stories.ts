import type { ComponentPropsAndSlots, StoryObj } from '@storybook/vue3-vite'
import { ref, watch } from 'vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'

type CspCheckboxProps = ComponentPropsAndSlots<typeof CspCheckbox>

const meta = {
  title: 'Éléments/Génériques/CspCheckbox',
  component: CspCheckbox,
  tags: ['autodocs'],
  parameters: {
    controls: {
      include: ['variant', 'modelValue', 'label', 'hint', 'size', 'disabled', 'indeterminate', 'error'],
    },
    docs: {
      description: {
        component: 'Primitive de case à cocher générique. Contrôlée via `modelValue` (v-model). L\'état optionnel `indeterminate` est uniquement visuel et doit être contrôlé par le parent.',
      },
    },
  },
  argTypes: {
    variant: {
      control: { type: 'radio' },
      options: ['default', 'checkbox-only'] satisfies NonNullable<CspCheckboxProps['variant']>[],
      description: 'Variant d\'affichage.',
      table: {
        type: { summary: '\'default\' | \'checkbox-only\'' },
        defaultValue: { summary: '\'default\'' },
      },
    },
    modelValue: {
      control: { type: 'boolean' },
      description: 'État coché (v-model).',
      table: {
        type: {
          summary: 'boolean',
        },
      },
    },
    label: {
      control: { type: 'text' },
      description: 'Libellé visible.',
      table: {
        type: {
          summary: 'string',
        },
      },
    },
    hint: {
      control: { type: 'text' },
      description: 'Texte d\'aide affiché sous le libellé et annoncé comme description de la case.',
      table: {
        type: {
          summary: 'string',
        },
      },
    },
    disabled: {
      control: { type: 'boolean' },
      description: 'Désactive la case à cocher.',
      table: {
        type: {
          summary: 'boolean',
        },
        defaultValue: {
          summary: 'false',
        },
      },
    },
    indeterminate: {
      control: { type: 'boolean' },
      description: 'Visuel à trois états : affiche un état indéterminé. Le parent doit le réinitialiser lors d\'une interaction utilisateur.',
      table: {
        type: {
          summary: 'boolean',
        },
        defaultValue: {
          summary: 'false',
        },
      },
    },
    size: {
      control: { type: 'radio' },
      options: ['sm', 'md', 'lg'] satisfies NonNullable<CspCheckboxProps['size']>[],
      description: 'Taille de la case à cocher.',
      table: {
        type: { summary: '\'sm\' | \'md\' | \'lg\'' },
        defaultValue: { summary: '\'md\'' },
      },
    },
    error: {
      control: { type: 'boolean' },
      description: 'Affiche la case à cocher en état d\'erreur.',
      table: {
        type: { summary: 'boolean' },
        defaultValue: { summary: 'false' },
      },
    },
    default: {
      control: false,
      table: {
        disable: true,
      },
    },
    class: {
      control: false,
      table: {
        disable: true,
      },
    },
    style: {
      control: false,
      table: {
        disable: true,
      },
    },
    key: {
      control: false,
      table: {
        disable: true,
      },
    },
    ref: {
      control: false,
      table: {
        disable: true,
      },
    },
    ref_for: {
      control: false,
      table: {
        disable: true,
      },
    },
    ref_key: {
      control: false,
      table: {
        disable: true,
      },
    },
  },
  args: {
    variant: 'default',
    modelValue: false,
    label: 'Accepter les conditions',
    disabled: false,
    indeterminate: false,
    size: 'md',
    error: false,
  },
  render: (args: CspCheckboxProps) => ({
    components: { CspCheckbox },
    setup() {
      const value = ref(Boolean(args.modelValue))
      const isIndeterminate = ref(Boolean(args.indeterminate))

      watch(
        () => args.modelValue,
        (next) => {
          value.value = Boolean(next)
        },
      )

      watch(
        () => args.indeterminate,
        (next) => {
          isIndeterminate.value = Boolean(next)
        },
      )

      function handleUpdate(nextValue: boolean) {
        value.value = nextValue

        if (isIndeterminate.value) {
          isIndeterminate.value = false
        }
      }

      return {
        args,
        value,
        isIndeterminate,
        handleUpdate,
      }
    },
    template: `
      <div style="height: 3rem; display: flex; align-items: center;">
        <CspCheckbox
          :variant="args.variant"
          :label="args.label"
          :hint="args.hint"
          :disabled="args.disabled"
          :indeterminate="isIndeterminate"
          :size="args.size"
          :error="args.error"
          :model-value="value"
          @update:model-value="handleUpdate"
        />
      </div>
    `,
  }),
}

export default meta
type Story = StoryObj<CspCheckboxProps>

export const Default: Story = {}

export const Disabled: Story = {
  args: {
    disabled: true,
  },
}

export const Indeterminate: Story = {
  args: {
    indeterminate: true,
    modelValue: false,
  },
}

export const WithHint: Story = {
  args: {
    label: 'Note privée',
    hint: 'Visible par vous uniquement',
  },
}

export const CheckboxOnly: Story = {
  args: {
    variant: 'checkbox-only',
    label: 'Sélectionner la ligne',
  },
  parameters: {
    docs: {
      description: {
        story: 'La variante `checkbox-only` masque le libellé visuel mais conserve `label` comme nom accessible. Fournir toujours un libellé explicite.',
      },
    },
  },
}

export const States: Story = {
  render: () => ({
    components: { CspCheckbox },
    setup() {
      const checked = ref(true)
      const unchecked = ref(false)
      return { checked, unchecked }
    },
    template: `
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-4);">
        <CspCheckbox v-model="unchecked" label="Non coché" />
        <CspCheckbox v-model="checked" label="Coché" />
        <CspCheckbox :model-value="false" :indeterminate="true" label="Indéterminé" />
        <CspCheckbox :model-value="false" :disabled="true" label="Désactivé" />
        <CspCheckbox :model-value="true" :disabled="true" label="Désactivé coché" />
        <CspCheckbox :model-value="false" :error="true" label="Erreur" />
        <CspCheckbox :model-value="true" :error="true" label="Erreur coché" />
      </div>
    `,
  }),
  parameters: {
    controls: { disable: true },
  },
}

export const Sizes: Story = {
  render: () => ({
    components: { CspCheckbox },
    setup() {
      const a = ref(true)
      const b = ref(true)
      const c = ref(true)
      return { a, b, c }
    },
    template: `
      <div style="display: flex; gap: var(--csp-space-12);">
        <div style="display: flex; flex-direction: column; gap: var(--csp-space-2);">
          <span style="font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">sm</span>
          <CspCheckbox v-model="a" label="Option" size="sm" />
        </div>
        <div style="display: flex; flex-direction: column; gap: var(--csp-space-2);">
          <span style="font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">md</span>
          <CspCheckbox v-model="b" label="Option" size="md" />
        </div>
        <div style="display: flex; flex-direction: column; gap: var(--csp-space-2);">
          <span style="font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">lg</span>
          <CspCheckbox v-model="c" label="Option" size="lg" />
        </div>
      </div>
    `,
  }),
  parameters: {
    controls: { disable: true },
  },
}
