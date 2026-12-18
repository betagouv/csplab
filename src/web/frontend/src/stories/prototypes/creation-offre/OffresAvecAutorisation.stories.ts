import type { StoryObj } from '@storybook/vue3-vite'
import type { PlacementSocle } from './variants/mvp/etapes'
import type { ApprovalPlacement, AuthorizationMark, ValidatorEntry, ValidatorWorkspace } from './variants/mvp/nav'
import AtsApp from './variants/mvp/AtsApp.vue'

interface StoryArgs {
  authorizationMark: AuthorizationMark
  approvalPlacement: ApprovalPlacement
  validatorEntry: ValidatorEntry
  validatorWorkspace: ValidatorWorkspace
  placement: PlacementSocle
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
    validatorEntry: {
      name: 'Entrée côté valideur',
      control: {
        type: 'inline-radio' as const,
        labels: {
          sidebar: 'Vue dédiée « Autorisations »',
          tab: 'Onglet « À autoriser »',
          filter: 'Filtre dans « En préparation »',
        },
      },
      options: ['sidebar', 'tab', 'filter'] satisfies ValidatorEntry[],
    },
    validatorWorkspace: {
      name: 'Poste de décision (valideur)',
      control: {
        type: 'inline-radio' as const,
        labels: {
          integrated: 'Références du poste sur place',
          linked: 'Lien vers l\'onglet Annonce',
        },
      },
      options: ['integrated', 'linked'] satisfies ValidatorWorkspace[],
    },
    authorizationMark: {
      name: 'Marque des champs d\'autorisation',
      control: {
        type: 'inline-radio' as const,
        labels: {
          'lock-only': 'Sobre (cadenas seul si verrouillé)',
          'mention': 'Icône et mention grise',
          'icon': 'Icône seule et légende',
          'badge': 'Pastille bleue initiale',
        },
      },
      options: ['lock-only', 'mention', 'icon', 'badge'] satisfies AuthorizationMark[],
    },
    placement: {
      name: 'Placement des champs d\'autorisation dans le formulaire',
      control: {
        type: 'inline-radio' as const,
        labels: {
          sur_place: 'Dans les étapes de l\'annonce',
          en_tete: 'Étape dédiée « Le recrutement à autoriser »',
        },
      },
      options: ['sur_place', 'en_tete'] satisfies PlacementSocle[],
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
    validatorEntry: 'tab' as ValidatorEntry,
    validatorWorkspace: 'linked' as ValidatorWorkspace,
    authorizationMark: 'mention' as AuthorizationMark,
    placement: 'sur_place' as PlacementSocle,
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
    template: '<AtsApp :depart="depart" :connecte="connecte" :validator-entry="args.validatorEntry" :validator-workspace="args.validatorWorkspace" :placement="args.placement" :authorization-mark="args.authorizationMark" :approval-placement="args.approvalPlacement" />',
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
export const ValideurListe: Story = { name: 'Valideur 1. Mes demandes à autoriser (onglet)', render: story({ nom: 'offres' }, VALIDEUR) }
export const ValideurVueDediee: Story = {
  name: 'Valideur 1 bis. File dédiée « Autorisations » (barre latérale)',
  args: { validatorEntry: 'sidebar', validatorWorkspace: 'integrated', authorizationMark: 'lock-only' },
  render: story({ nom: 'autorisations' }, VALIDEUR),
}
export const ValideurFiltrePreparation: Story = {
  name: 'Valideur 1 ter. Filtre dans « En préparation »',
  args: { validatorEntry: 'filter', validatorWorkspace: 'integrated', authorizationMark: 'lock-only' },
  render: story({ nom: 'offres' }, VALIDEUR),
}
export const Valideur: Story = { name: 'Valideur 2. Vérifier une demande (renvoi Annonce)', render: story({ nom: 'offre', id: 'OFF-2026-0160' }, VALIDEUR) }
export const ValideurPosteIntegre: Story = {
  name: 'Valideur 2 bis. Vérifier et renseigner les références sur place',
  args: { validatorEntry: 'sidebar', validatorWorkspace: 'integrated', authorizationMark: 'lock-only' },
  render: story({ nom: 'offre', id: 'OFF-2026-0160', section: 'autorisation' }, VALIDEUR),
}
export const SocleVerrouilleSobre: Story = {
  name: '7 bis. Autorisée (champs verrouillés sans badges répétés)',
  args: { authorizationMark: 'lock-only', placement: 'sur_place' },
  render: story({ nom: 'rediger', id: 'OFF-2026-0159' }),
}
