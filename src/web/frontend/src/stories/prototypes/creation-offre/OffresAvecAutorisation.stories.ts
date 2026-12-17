import type { StoryObj } from '@storybook/vue3-vite'
import type { ApprovalPlacement, AuthorizationMark } from './variants/mvp/nav'
import AtsApp from './variants/mvp/AtsApp.vue'

interface StoryArgs {
  authorizationMark: AuthorizationMark
  approvalPlacement: ApprovalPlacement
}

const meta = {
  title: 'Prototypes/Offres avec autorisation',
  id: 'prototypes-offre-autorisation',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Organisme avec un circuit d\'autorisation : Bureau recrutement et Bureau budget, en parallèle. Stories 1 à 9 : '
          + 'Camille Moreau, qui rédige les offres et valide aussi pour le Bureau recrutement. Stories « Valideur » : Paul '
          + 'Martin (Bureau budget), qui valide les demandes. Hypothèses et décisions : NOTES.md.',
      },
    },
  },
  argTypes: {
    authorizationMark: {
      name: 'Marque des champs d\'autorisation',
      control: {
        type: 'inline-radio' as const,
        labels: {
          mention: 'Icône et mention grise',
          icon: 'Icône seule et légende',
          badge: 'Pastille bleue initiale',
        },
      },
      options: ['mention', 'icon', 'badge'] satisfies AuthorizationMark[],
    },
    approvalPlacement: {
      name: 'Suivi d\'autorisation (page offre)',
      control: {
        type: 'inline-radio' as const,
        labels: {
          sidebar: 'Colonne latérale et onglet dédié',
          top: 'Onglet dédié seul',
        },
      },
      options: ['sidebar', 'top'] satisfies ApprovalPlacement[],
    },
  },
  args: {
    authorizationMark: 'mention' as AuthorizationMark,
    approvalPlacement: 'sidebar' as ApprovalPlacement,
  },
}

export default meta
type Story = StoryObj<StoryArgs>

const VALIDEUR = 'Paul Martin'

function story(depart: Record<string, unknown>, connecte?: string): Story['render'] {
  return (args: StoryArgs) => ({
    components: { AtsApp },
    setup: () => ({ args, depart, connecte }),
    template: '<AtsApp :depart="depart" :connecte="connecte" :authorization-mark="args.authorizationMark" :approval-placement="args.approvalPlacement" />',
  })
}

export const MesOffres: Story = { name: '1. Mes offres d\'emploi', render: story({ nom: 'offres' }) }
export const Creer: Story = { name: '2. Créer une offre', render: story({ nom: 'creation' }) }
export const Brouillon: Story = { name: '3. Brouillon à compléter', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }) }
export const DemandePossible: Story = { name: '4. Prête pour la demande d\'autorisation', render: story({ nom: 'offre', id: 'OFF-2026-0145', section: 'autorisation' }) }
export const EnAttente: Story = { name: '5. En attente d\'autorisation', render: story({ nom: 'offre', id: 'OFF-2026-0148' }) }
export const Correction: Story = { name: '6. Correction demandée', render: story({ nom: 'offre', id: 'OFF-2026-0153' }) }
export const AutoriseeACompleter: Story = { name: '7. Autorisée, à compléter avant de publier', render: story({ nom: 'offre', id: 'OFF-2026-0159' }) }
export const Autorisee: Story = { name: '8. Autorisée, prête à publier', render: story({ nom: 'offre', id: 'OFF-2026-0158' }) }
export const Refusee: Story = { name: '9. Refusée', render: story({ nom: 'offre', id: 'OFF-2026-0140' }) }
export const ValideurListe: Story = { name: 'Valideur 1. Mes demandes à autoriser', render: story({ nom: 'offres' }, VALIDEUR) }
export const Valideur: Story = { name: 'Valideur 2. Vérifier une demande', render: story({ nom: 'offre', id: 'OFF-2026-0160' }, VALIDEUR) }
