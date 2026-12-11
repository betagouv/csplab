import type { StoryObj } from '@storybook/vue3-vite'
import type { PlacementSocle } from './variants/mvp/etapes'
import AtsApp from './variants/mvp/AtsApp.vue'

// Création manuelle des offres, parcours AVEC autorisation (doc PO « Création manuelle des offres », section 4) :
// brouillon → en attente d'autorisation → autorisée → publiée. La demande est possible dès que le socle est rempli,
// que l'annonce soit complète ou non. Copie du proto « Offres sans autorisation (MVP) » du 11/12/2026, qui reste à côté.
// Deux variantes pour repérer le socle : 1, sur place, dans les étapes habituelles ; 2, réuni dans une étape en tête.
const meta = {
  title: 'Prototypes/Offres avec autorisation',
  id: 'prototypes-offre-autorisation',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Organisme avec un circuit d\'autorisation : Bureau recrutement et Bureau budget, en parallèle. Le compte connecté, '
          + 'Camille Moreau, est aussi valideuse du Bureau recrutement. Variante 1 : les champs nécessaires à la demande restent dans '
          + 'leurs étapes, marqués « Pour l\'autorisation », avec un suivi sous la liste des étapes. Variante 2 : une première étape '
          + '« Le recrutement à autoriser » les réunit. Hypothèses : NOTES.md.',
      },
    },
  },
}

export default meta
type Story = StoryObj

function story(depart: Record<string, unknown>, placement: PlacementSocle = 'sur_place'): Story['render'] {
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart, placement }),
    template: '<AtsApp :depart="depart" :placement="placement" />',
  })
}

// --- Variante 1 : sur place ---
export const V1Creer: Story = { name: '1. Sur place — créer une offre', render: story({ nom: 'creation' }) }
export const V1Brouillon: Story = { name: '1 bis. Sur place — brouillon à compléter', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }) }
export const V1Interne: Story = { name: '1 ter. Sur place — étape « Informations internes »', render: story({ nom: 'rediger', id: 'OFF-2026-0151', etape: 5 }) }
export const V1Correction: Story = { name: '1 quater. Sur place — correction demandée', render: story({ nom: 'rediger', id: 'OFF-2026-0153' }) }

// --- Variante 2 : une étape en tête ---
export const V2Creer: Story = { name: '2. Étape en tête — créer une offre', render: story({ nom: 'creation' }, 'en_tete') }
export const V2Brouillon: Story = { name: '2 bis. Étape en tête — brouillon à compléter', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }, 'en_tete') }
export const V2Correction: Story = { name: '2 ter. Étape en tête — correction demandée', render: story({ nom: 'rediger', id: 'OFF-2026-0153' }, 'en_tete') }

// --- Commun aux deux variantes (affiché ici avec la variante 1) ---
export const MesOffres: Story = { name: '3. Mes offres d\'emploi', render: story({ nom: 'offres' }) }
export const DemandePossible: Story = { name: '4. Page de l\'offre — demande possible', render: story({ nom: 'offre', id: 'OFF-2026-0145' }) }
export const EnAttente: Story = { name: '5. En attente d\'autorisation — vue du demandeur', render: story({ nom: 'offre', id: 'OFF-2026-0148' }) }
export const Valideur: Story = { name: '6. En attente d\'autorisation — vue du valideur', render: story({ nom: 'offre', id: 'OFF-2026-0160' }) }
export const Autorisee: Story = { name: '7. Autorisée — prête à publier', render: story({ nom: 'offre', id: 'OFF-2026-0158' }) }
export const Refusee: Story = { name: '8. Refusée', render: story({ nom: 'offre', id: 'OFF-2026-0140' }) }
