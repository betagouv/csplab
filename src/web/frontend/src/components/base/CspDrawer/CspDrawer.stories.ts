import type { ComponentPropsAndSlots, StoryObj } from '@storybook/vue3-vite'
import { DialogClose } from 'reka-ui'
import { ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'

type CspDrawerProps = ComponentPropsAndSlots<typeof CspDrawer>

const meta = {
  title: 'Éléments/Génériques/CspDrawer',
  component: CspDrawer,
  tags: ['autodocs'],
  parameters: {
    controls: {
      include: ['open', 'defaultOpen', 'modal', 'overlay', 'side', 'size', 'title', 'description', 'ariaLabel', 'showClose', 'closeLabel'],
    },
    docs: {
      description: {
        component: 'Tiroir générique (panneau latéral). Expose `--csp-drawer-body-gap`, l\'espacement vertical entre les blocs du contenu, que le conteneur placé dans le slot par défaut applique avec `gap`. Un formulaire placé dans le slot par défaut met ses boutons dans `CspDrawerFooter`, qui les affiche dans le pied ; le bouton de soumission porte alors `form` avec l\'id du formulaire.',
      },
    },
  },
  argTypes: {
    open: {
      control: { type: 'boolean' },
      description: 'État d\'ouverture contrôlé. Liez avec `v-model:open`.',
      table: {
        type: {
          summary: 'boolean',
        },
      },
    },
    defaultOpen: {
      control: { type: 'boolean' },
      description: 'État d\'ouverture initial non contrôlé (utilisez quand `open` n\'est pas contrôlé).',
      table: {
        type: {
          summary: 'boolean',
        },
        defaultValue: {
          summary: 'false',
        },
      },
    },
    modal: {
      control: { type: 'boolean' },
      description: 'Si vrai, capture le focus et désactive les interactions extérieures.',
      table: {
        type: {
          summary: 'boolean',
        },
        defaultValue: {
          summary: 'true',
        },
      },
    },
    overlay: {
      control: { type: 'boolean' },
      description: 'Si faux, n\'affiche pas le fond assombri derrière le tiroir. Utile quand une autre modale peut s\'ouvrir par-dessus.',
      table: {
        type: {
          summary: 'boolean',
        },
        defaultValue: {
          summary: 'true',
        },
      },
    },
    side: {
      control: { type: 'radio' },
      options: ['left', 'right'] satisfies NonNullable<CspDrawerProps['side']>[],
      description: 'Côté auquel le tiroir est attaché.',
      table: {
        type: {
          summary: 'left | right',
        },
        defaultValue: {
          summary: 'right',
        },
      },
    },
    size: {
      control: { type: 'radio' },
      options: ['xs', 'sm', 'md', 'lg', 'xl', 'full'] satisfies NonNullable<CspDrawerProps['size']>[],
      description: 'Preset de largeur du tiroir.',
      table: {
        type: {
          summary: 'xs | sm | md | lg | xl | full',
        },
        defaultValue: {
          summary: 'md',
        },
      },
    },
    title: {
      control: { type: 'text' },
      description: 'Texte du titre (ou utilisez le slot `title`). Recommandé pour l\'accessibilité.',
      table: {
        type: {
          summary: 'string | null',
        },
      },
    },
    description: {
      control: { type: 'text' },
      description: 'Texte de description (ou utilisez le slot `description`).',
      table: {
        type: {
          summary: 'string | null',
        },
      },
    },
    ariaLabel: {
      control: { type: 'text' },
      description: 'Libellé accessible utilisé lorsqu\'aucun titre n\'est fourni.',
      table: {
        type: {
          summary: 'string',
        },
      },
    },
    showClose: {
      control: { type: 'boolean' },
      description: 'Indique s\'il faut afficher un bouton de fermeture dans l\'en-tête.',
      table: {
        type: {
          summary: 'boolean',
        },
        defaultValue: {
          summary: 'true',
        },
      },
    },
    closeLabel: {
      control: { type: 'text' },
      description: 'Libellé accessible du bouton de fermeture.',
      table: {
        type: {
          summary: 'string',
        },
        defaultValue: {
          summary: 'Fermer',
        },
      },
    },
    trigger: {
      control: false,
      table: {
        disable: true,
      },
    },
    footer: {
      control: false,
      table: {
        disable: true,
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
    defaultOpen: false,
    modal: true,
    overlay: true,
    side: 'right',
    size: 'md',
    title: 'Titre du tiroir',
    description: 'Informations complémentaires sur ce panneau.',
    showClose: true,
    closeLabel: 'Fermer',
  },
  render: (args: CspDrawerProps) => ({
    components: { CspButton, CspDrawer, DialogClose },
    setup() {
      const open = ref(Boolean(args.open))

      watch(
        () => args.open,
        (value) => {
          if (value === undefined) {
            return
          }

          open.value = value
        },
      )

      function handleUpdateOpen(value: boolean) {
        open.value = value
      }

      return { args, open, handleUpdateOpen }
    },
    template: `
      <CspDrawer
        v-bind="args"
        :open="args.open === undefined ? undefined : open"
        @update:open="handleUpdateOpen"
      >
        <template #trigger>
          <CspButton
            label="Ouvrir le tiroir"
            variant="primary"
          />
        </template>

        <p style="font-size: var(--csp-font-size-sm);">
          Contenu principal du tiroir, placé dans le slot par défaut
        </p>

        <div style="height: 12rem;" />

        <template #footer>
          <DialogClose as-child>
            <CspButton
              label="Fermer"
              variant="secondary"
            />
          </DialogClose>
        </template>
      </CspDrawer>
    `,
  }),
}

export default meta
type Story = StoryObj<CspDrawerProps>

export const Default: Story = {}

export const Controlled: Story = {
  args: {
    open: false,
  },
}

export const Sides: Story = {
  render: args => ({
    components: { CspDrawer, CspButton },
    setup() {
      const sides = ['left', 'right'] as const
      return { args, sides }
    },
    template: `
      <div style="display: flex; gap: var(--csp-space-6); flex-wrap: wrap;">
        <CspDrawer
          v-for="s in sides"
          :key="s"
          v-bind="args"
          :side="s"
        >
          <template #trigger>
            <CspButton
              :label="'Ouvrir (' + s + ')'"
              variant="secondary"
            />
          </template>

          <p style="font-size: var(--csp-font-size-sm);">Side: <strong>{{ s }}</strong></p>
        </CspDrawer>
      </div>
    `,
  }),
}

export const Sizes: Story = {
  render: args => ({
    components: { CspDrawer, CspButton },
    setup() {
      const sizes = ['xs', 'sm', 'md', 'lg', 'xl', 'full'] as const
      return { args, sizes }
    },
    template: `
      <div style="display: flex; gap: var(--csp-space-6); flex-wrap: wrap;">
        <CspDrawer
          v-for="s in sizes"
          :key="s"
          v-bind="args"
          :size="s"
        >
          <template #trigger>
            <CspButton
              :label="'Ouvrir (' + s + ')'"
              variant="secondary"
            />
          </template>

          <p style="font-size: var(--csp-font-size-sm);">Size: <strong>{{ s }}</strong></p>
        </CspDrawer>
      </div>
    `,
  }),
}

export const WithStart: Story = {
  name: 'Avec une action en tête',
  args: {
    showClose: false,
  },
  render: args => ({
    components: { CspDrawer, CspButton, DialogClose },
    setup() {
      return { args }
    },
    template: `
      <CspDrawer v-bind="args">
        <template #trigger>
          <CspButton
            label="Ouvrir le tiroir"
            variant="primary"
          />
        </template>

        <template #start>
          <DialogClose as-child>
            <CspButton
              variant="tertiary-no-outline"
              size="sm"
              icon="ri:arrow-left-line"
              aria-label="Revenir"
            />
          </DialogClose>
        </template>

        <p style="font-size: var(--csp-font-size-sm);">
          Le slot start place une action avant le titre, par exemple un retour qui remplace le bouton de fermeture.
        </p>
      </CspDrawer>
    `,
  }),
}

export const WithEnd: Story = {
  name: 'Avec des actions en fin d’en-tête',
  render: args => ({
    components: { CspDrawer, CspButton },
    setup() {
      return { args }
    },
    template: `
      <CspDrawer v-bind="args">
        <template #trigger>
          <CspButton
            label="Ouvrir le tiroir"
            variant="primary"
          />
        </template>

        <template #end>
          <CspButton
            label="Action principale"
            size="sm"
          />
        </template>

        <p style="font-size: var(--csp-font-size-sm);">
          Le slot end place des actions à droite du titre, avant le bouton de fermeture.
        </p>
      </CspDrawer>
    `,
  }),
}
