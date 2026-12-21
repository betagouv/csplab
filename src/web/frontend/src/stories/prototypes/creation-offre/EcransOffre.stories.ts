import type { StoryObj } from '@storybook/vue3-vite'
import type { Ecran, SaveLabelsMode, SectionFraming, StepperVariant } from './variants/mvp/nav'
import AtsApp from './variants/mvp/AtsApp.vue'

interface FullFlowArgs {
  stepperVariant: StepperVariant
  sectionFraming: SectionFraming
  saveLabels: SaveLabelsMode
}

const meta = {
  title: 'Prototypes/Offre (sans autorisation)/Écrans',
  id: 'prototypes-offre-ecrans',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Parcours complet de création et de gestion d\'offre sans circuit d\'autorisation (périmètre de janvier), assemblé à partir des compositions isolées et aligné sur les règles métier du 16 décembre.',
      },
    },
  },
  argTypes: {
    stepperVariant: {
      name: 'Suivi des étapes',
      control: {
        type: 'inline-radio' as const,
        labels: {
          'compact-numbered': 'Compact type menu DSFR',
          'compact-stacked': 'Compact type menu DSFR (précision sous le titre)',
          'alice-2ter': 'Allégé à barre par partie (2 ter Alice)',
          'detailed': 'Détaillé initial (#2940)',
        },
      },
      options: ['compact-numbered', 'compact-stacked', 'alice-2ter', 'detailed'] satisfies StepperVariant[],
    },
    sectionFraming: {
      name: 'Page offre : sections',
      control: {
        type: 'inline-radio' as const,
        labels: {
          cards: 'Sections encadrées sans arrondi',
          dividers: 'Filets horizontaux simples',
        },
      },
      options: ['cards', 'dividers'] satisfies SectionFraming[],
    },
    saveLabels: {
      name: 'Enregistrement du brouillon',
      control: {
        type: 'inline-radio' as const,
        labels: {
          'autosave': 'À chaque champ (Continuer / Fermer)',
          'explicit-save': 'À chaque étape (Enregistrer et continuer / quitter)',
        },
      },
      options: ['autosave', 'explicit-save'] satisfies SaveLabelsMode[],
    },
  },
  args: {
    stepperVariant: 'compact-numbered' as StepperVariant,
    sectionFraming: 'cards' as SectionFraming,
    saveLabels: 'explicit-save' as SaveLabelsMode,
  },
}

export default meta
type Story = StoryObj<FullFlowArgs>

function fullFlowStory(startScreen: Ecran): Story['render'] {
  return (args: FullFlowArgs) => ({
    components: { AtsApp },
    setup: () => ({ args, startScreen }),
    template: '<AtsApp :depart="startScreen" :with-authorization="false" :stepper-variant="args.stepperVariant" :section-framing="args.sectionFraming" :save-labels="args.saveLabels" />',
  })
}

export const ListeOffres: Story = {
  name: '1. Liste des offres et bloc À faire',
  render: fullFlowStory({ nom: 'offres' }),
}

export const FormulaireBrouillon: Story = {
  name: '2. Formulaire : Le poste (étape 1)',
  render: fullFlowStory({ nom: 'rediger', id: 'OFF-2026-0151', etape: 1 }),
}

export const FormulaireEnvironnement: Story = {
  name: '3. Formulaire : Environnement de travail (étape 4)',
  render: fullFlowStory({ nom: 'rediger', id: 'OFF-2026-0151', etape: 4 }),
}

export const FormulaireMode: Story = {
  name: '4. Formulaire : Mode de candidature (étape 5)',
  render: fullFlowStory({ nom: 'rediger', id: 'OFF-2026-0151', etape: 5 }),
}

export const ApercuPublication: Story = {
  name: '5. Formulaire : Aperçu et publication',
  render: fullFlowStory({ nom: 'rediger', id: 'OFF-2026-0158', etape: 10 }),
}

export const PageOffre: Story = {
  name: '6. Page de lecture et modification d\'une offre',
  render: fullFlowStory({ nom: 'offre', id: 'OFF-2026-0158' }),
}
