import type { StoryObj } from '@storybook/vue3-vite'
import AtsApp from './variants/mvp/AtsApp.vue'

// Création manuelle des offres, parcours AVEC autorisation (doc PO « Création manuelle des offres », section 4) :
// brouillon → en attente d'autorisation → autorisée → publiée. La demande est possible dès que le socle est rempli,
// que l'annonce soit complète ou non. Copie du proto « Offres sans autorisation (MVP) » du 11/12/2026, qui reste à côté.
// Les champs du socle restent dans leurs étapes, marqués « Pour l'autorisation ». La variante « étape en tête » est
// écartée (Alice, 11/12/2026) : voir NOTES.md.
const meta = {
  title: 'Prototypes/Offres avec autorisation',
  id: 'prototypes-offre-autorisation',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Organisme avec un circuit d\'autorisation : Bureau recrutement et Bureau budget, en parallèle. Stories 1 à 9 : '
          + 'Camille Moreau, qui rédige les offres et valide aussi pour le Bureau recrutement. Stories « Valideur » : Paul '
          + 'Martin (Bureau budget), qui ne fait que valider. Les champs nécessaires à la demande restent dans '
          + 'leurs étapes, marqués « Pour l\'autorisation ». Hypothèses : NOTES.md.',
      },
    },
  },
}

export default meta
type Story = StoryObj

const VALIDEUR = 'Paul Martin'

function story(depart: Record<string, unknown>, connecte?: string): Story['render'] {
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart, connecte }),
    template: '<AtsApp :depart="depart" :connecte="connecte" />',
  })
}

// Côté demandeur, dans l'ordre du parcours (Alice, 11/12/2026), puis côté valideur (Alice, 16/12/2026). Les données sont
// les mêmes : une demande envoyée dans une story se retrouve chez le valideur, dans le même onglet du navigateur.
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
