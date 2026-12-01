import type { StoryObj } from '@storybook/vue3-vite'
import GestionOrganismes from './variants/regles/GestionOrganismes.vue'

// Colonne « Superviseurs » du tableau « Gestion des organismes » : comptes créés et invitations en attente.
// Une ligne par état à comparer (règles d'Alice, 01/12/2026). Hypothèses : NOTES.md.
const meta = {
  title: 'Prototypes/Superviseurs des organismes',
  id: 'prototypes-superviseurs-organismes',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Huit organismes, un par état : 1 compte ; 1 invitation ; 2 comptes ; 1 compte + 1 invitation ; 3 comptes ; '
          + '3 dont 1 invitation ; 4 mêlant comptes et invitations ; aucun superviseur. Le reste du tableau est celui de l\'application.',
      },
    },
  },
}

export default meta
type Story = StoryObj

export const Tableau: Story = {
  name: 'Gestion des organismes — colonne Superviseurs',
  render: () => ({
    components: { GestionOrganismes },
    template: '<GestionOrganismes />',
  }),
}
