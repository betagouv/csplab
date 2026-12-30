import type { StoryObj } from '@storybook/vue3-vite'
import type { PlacementSocle } from './variants/mvp/etapes'
import type { ApprovalPlacement, AuthorizationMark, Ecran, ValidatorEntry, ValidatorWorkspace } from './variants/mvp/nav'
import { computed } from 'vue'
import AtsApp from './variants/mvp/AtsApp.vue'

interface StoryArgs {
  authorizationMark: AuthorizationMark
  approvalPlacement: ApprovalPlacement
  validatorEntry: ValidatorEntry
  validatorWorkspace: ValidatorWorkspace
  placement: PlacementSocle
}

const meta = {
  title: 'Prototypes/Offre (avec autorisation)/Écrans',
  id: 'prototypes-offre-autorisation',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Parcours assemblé avec circuit d\'autorisation (Bureau recrutement et Bureau budget en parallèle). Les variantes d\'exploration (entrée valideur, saisie des références sur place, signalement des champs verrouillés) se basculent depuis les Controls Storybook.',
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
          tab_suivi: 'Onglet « À autoriser » avec À traiter / Traitées',
          filter: 'Filtre dans « En préparation »',
        },
      },
      options: ['sidebar', 'tab', 'tab_suivi', 'filter'] satisfies ValidatorEntry[],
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
    validatorWorkspace: 'integrated' as ValidatorWorkspace,
    authorizationMark: 'lock-only' as AuthorizationMark,
    placement: 'sur_place' as PlacementSocle,
    approvalPlacement: 'sidebar' as ApprovalPlacement,
  },
}

export default meta
type Story = StoryObj<StoryArgs>

const VALIDEUR = 'Paul Martin'

function story(depart: Ecran | ((args: StoryArgs) => Ecran), connecte?: string): Story['render'] {
  return (args: StoryArgs) => ({
    components: { AtsApp },
    setup() {
      const initialScreen = computed(() => (typeof depart === 'function' ? depart(args) : depart))
      return { args, initialScreen, connecte }
    },
    template: '<AtsApp :key="args.validatorEntry" :depart="initialScreen" :connecte="connecte" :validator-entry="args.validatorEntry" :validator-workspace="args.validatorWorkspace" :placement="args.placement" :authorization-mark="args.authorizationMark" :approval-placement="args.approvalPlacement" />',
  })
}

export const MesOffres: Story = { name: '1. Mes offres d\'emploi', render: story({ nom: 'offres' }) }
export const Brouillon: Story = { name: '2. Formulaire : brouillon à compléter', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }) }
export const DemandePossible: Story = { name: '3. Demande prête à envoyer', render: story({ nom: 'offre', id: 'OFF-2026-0145', section: 'autorisation' }) }
export const EnAttente: Story = { name: '4. En attente d\'autorisation (demandeur)', render: story({ nom: 'offre', id: 'OFF-2026-0148' }) }
export const Correction: Story = { name: '5. Correction demandée', render: story({ nom: 'offre', id: 'OFF-2026-0153' }) }
export const AutoriseeACompleter: Story = { name: '6. Autorisée, à compléter avant de publier', render: story({ nom: 'rediger', id: 'OFF-2026-0159' }) }
export const Autorisee: Story = { name: '7. Autorisée, prête à publier', render: story({ nom: 'offre', id: 'OFF-2026-0158' }) }
export const Refusee: Story = { name: '8. Refusée', render: story({ nom: 'offre', id: 'OFF-2026-0140' }) }
export const ValideurListe: Story = {
  name: '9. Valideur : file des demandes à autoriser',
  render: story(args => (args.validatorEntry === 'sidebar' ? { nom: 'autorisations' } : { nom: 'offres' }), VALIDEUR),
}
// Piste de Marion (30/12/2026) : voir aussi les demandes déjà traitées, ici dans l'onglet « À autoriser ».
export const ValideurSuivi: Story = {
  name: '11. Valideur : demandes à traiter et traitées (onglet avec sélecteur)',
  args: { validatorEntry: 'tab_suivi' },
  render: story({ nom: 'offres' }, VALIDEUR),
}
export const Valideur: Story = {
  name: '10. Valideur : examiner une demande et décider',
  render: story({ nom: 'offre', id: 'OFF-2026-0160', section: 'autorisation' }, VALIDEUR),
}
