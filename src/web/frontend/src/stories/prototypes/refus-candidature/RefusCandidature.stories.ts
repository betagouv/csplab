import type { StoryObj } from '@storybook/vue3-vite'
import RefuserPuisEcrire from './variants/messagerie/RefuserPuisEcrire.vue'

// Refus de candidature (Alice, 02 et 03/12/2026), d'après les retours des testeurs : on ne sait pas ce qui part au
// candidat. Seule la piste « refuser, puis écrire » est gardée. Hypothèses : NOTES.md.
const meta = {
  title: 'Prototypes/Refus de candidature',
  id: 'prototypes-refus-candidature',
  parameters: { layout: 'fullscreen' },
}

export default meta

// Menu de gauche replié à l'ouverture, pour les diapositives ; le réglage d'avant est remis ensuite.
const SIDEBAR = 'csp_sidebar_state'
let avant: string | null = null

export const KanbanActuel: StoryObj = {
  name: 'Refuser, puis écrire au candidat',
  render: () => ({ components: { RefuserPuisEcrire }, template: '<RefuserPuisEcrire />' }),
  beforeEach: () => {
    avant = localStorage.getItem(SIDEBAR)
    localStorage.setItem(SIDEBAR, 'false')
  },
  play: () => {
    if (avant === null) {
      localStorage.removeItem(SIDEBAR)
    }
    else {
      localStorage.setItem(SIDEBAR, avant)
    }
  },
}
