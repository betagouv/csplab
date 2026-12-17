import type { StoryObj } from '@storybook/vue3-vite'
import AtsApp from './variants/mvp/AtsApp.vue'
import { choixRole } from './vraie-app/equipe'

const meta = {
  title: 'Prototypes/Offres sans autorisation (MVP)',
  id: 'prototypes-offre-mvp',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Organisme sans circuit d\'autorisation (lot de janvier), branché sur le dossier unique harmonisé DSFR. '
          + 'Conserve tous les identifiants de stories référencés dans les User Stories #2929 à #3014.',
      },
    },
  },
}

export default meta
type Story = StoryObj

function story(depart: Record<string, unknown>, publier = true, options: { competences?: 'colonnes' | 'tags', sansLinkedin?: boolean, ordre?: 'classique' | 'entonnoir', navAllegee?: boolean } = {}): Story['render'] {
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart, publier, options }),
    template: '<AtsApp :depart="depart" :publier="publier" :with-authorization="false" section-framing="cards" v-bind="options" />',
  })
}

export const MesOffres: Story = { name: '1. Mes offres d\'emploi', render: story({ nom: 'offres' }) }
export const Creer: Story = { name: '2. Créer une offre — formulaire vide en étapes', render: story({ nom: 'creation' }) }
export const NavAllegee: Story = { name: '2 ter. Test — suivi des étapes allégé', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }, true, { navAllegee: true }) }
export const Rediger: Story = { name: '3. Formulaire en étapes — brouillon à compléter', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }) }
export const MetierColonnes: Story = { name: '3 bis. Le métier — compétences en deux colonnes', render: story({ nom: 'rediger', id: 'OFF-2026-0145', etape: 1 }) }
export const Brouillon: Story = { name: '4. Offre en préparation complète — page de l\'offre en blocs', render: story({ nom: 'offre', id: 'OFF-2026-0145' }) }
export const Publier: Story = { name: '5. Publier — date de fin, puis onglet Recrutement', render: story({ nom: 'rediger', id: 'OFF-2026-0145', etape: 8 }) }
export const Publiee: Story = { name: '6. Offre publiée — modifiable, prolonger ou retirer', render: story({ nom: 'offre', id: 'OFF-2026-0131' }) }
export const FinProche: Story = { name: '6 bis. Offre publiée qui se termine dans 4 jours', render: story({ nom: 'offre', id: 'OFF-2026-0118' }) }
export const Depubliee: Story = { name: '7. Publication terminée — remettre en ligne avec une nouvelle date', render: story({ nom: 'offre', id: 'OFF-2026-0122' }) }
export const Duplication: Story = { name: '8. Offre en préparation issue d\'une duplication', render: story({ nom: 'offre', id: 'OFF-2026-0156' }) }
export const SansDroitPublier: Story = { name: '9. Agent sans le droit « Publier »', render: story({ nom: 'offre', id: 'OFF-2026-0145' }, false) }
export const Recrutements: Story = { name: '10. Mes recrutements', render: story({ nom: 'recrutements' }) }
export const Parametres: Story = { name: '11. Paramètres de l\'organisme (vrais écrans)', render: story({ nom: 'parametres' }) }

async function attendre<T>(trouver: () => T | null | undefined, delai = 10000): Promise<T> {
  const debut = Date.now()
  while (Date.now() - debut < delai) {
    const t = trouver()
    if (t) {
      return t
    }
    await new Promise(r => setTimeout(r, 100))
  }
  throw new Error('Élément introuvable')
}

const SIDEBAR = 'csp_sidebar_state'
let sidebarAvant: string | null = null

function replierMenu(): void {
  sidebarAvant = localStorage.getItem(SIDEBAR)
  localStorage.setItem(SIDEBAR, 'false')
}

function remettreMenu(): void {
  if (sidebarAvant === null) {
    localStorage.removeItem(SIDEBAR)
  }
  else {
    localStorage.setItem(SIDEBAR, sidebarAvant)
  }
}

function ouvrirDroits(personne: string): Pick<Story, 'beforeEach' | 'play'> {
  return {
    beforeEach: replierMenu,
    play: async () => {
      const bouton = await attendre(() => document.querySelector<HTMLElement>(`[aria-label="Actions pour ${personne}"]`))
      remettreMenu()
      bouton.focus()
      bouton.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true }))
      const item = await attendre(() => [...document.querySelectorAll<HTMLElement>('[role="menuitem"]')]
        .find(e => e.textContent?.includes('Modifier les droits') || e.textContent?.includes('Modifier le rôle')))
      item.click()
    },
  }
}

export const ParametresDroits: Story = {
  name: '11 bis. Paramètres — modifier le rôle d\'un agent',
  render: story({ nom: 'parametres' }),
  ...ouvrirDroits('Julien Lefèvre'),
}

export const Televersee: Story = { name: '12. Offre téléversée — candidatures gérées hors ATS', render: story({ nom: 'offre', id: 'OFF-2026-0112' }) }
export const SansLinkedin: Story = { name: '13. Multidiffusion — LinkedIn désactivé par l\'organisme', render: story({ nom: 'rediger', id: 'OFF-2026-0145', etape: 9 }, true, { sansLinkedin: true }) }
export const OngletRecrutement: Story = { name: '14. Offre en ligne — onglet Recrutement', render: story({ nom: 'offre', id: 'OFF-2026-0131', section: 'recrutement' }) }

export const EquipeRoles: Story = {
  name: '14 bis. Équipe d\'un recrutement — modifier le rôle et l\'étiquette',
  render: story({ nom: 'recrutement', id: 'OFF-2026-0131', vue: 'equipe' }),
  ...ouvrirDroits('Jeanne Dupont'),
}

const droitsJeanne = ouvrirDroits('Jeanne Dupont')
export const EquipeDroits: Story = {
  name: '14 quater. Équipe d\'un recrutement — modifier le rôle et l\'étiquette, panneau existant (ticket 1888)',
  render: story({ nom: 'recrutement', id: 'OFF-2026-0131', vue: 'equipe' }),
  play: droitsJeanne.play,
  beforeEach: () => {
    replierMenu()
    choixRole.value = 'boutons'
    return () => {
      choixRole.value = 'tableau'
    }
  },
}

export const RecrutementKanban: Story = {
  name: '14 ter. Recrutement — kanban des candidatures',
  render: story({ nom: 'recrutement', id: 'OFF-2026-0131' }),
  beforeEach: replierMenu,
  play: async () => {
    await attendre(() => document.querySelector('[role="tablist"]'))
    remettreMenu()
  },
}

export const ClotureAvecRetenu: Story = { name: '15. Clore un recrutement — un candidat retenu', render: story({ nom: 'recrutement', id: 'OFF-2026-0131' }) }
export const ClotureSansRetenu: Story = { name: '15 bis. Clore un recrutement — publication terminée, personne de retenu', render: story({ nom: 'recrutement', id: 'OFF-2026-0122' }) }
