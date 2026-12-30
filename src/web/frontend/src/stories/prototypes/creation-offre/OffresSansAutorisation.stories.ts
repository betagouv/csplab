import type { StoryObj } from '@storybook/vue3-vite'
import AtsApp from './variants/mvp/AtsApp.vue'
import { choixRole } from './vraie-app/equipe'

const meta = {
  title: 'Prototypes/Offre (sans autorisation)/Référence US (liens issues)',
  id: 'prototypes-offre-mvp',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Stories conservées pour la compatibilité des liens directs dans les issues GitHub ouvertes (#2455, #2929 à #3029), branchées sur le code harmonisé DSFR.',
      },
    },
  },
}

export default meta
type Story = StoryObj

function story(depart: Record<string, unknown>, publier = true, options: { competences?: 'colonnes' | 'tags', sansLinkedin?: boolean, ordre?: 'classique' | 'entonnoir', navAllegee?: boolean, organismeAts?: boolean } = {}): Story['render'] {
  return () => ({
    components: { AtsApp },
    setup: () => ({ depart, publier, options }),
    template: '<AtsApp :depart="depart" :publier="publier" :with-authorization="false" section-framing="cards" v-bind="options" />',
  })
}

export const MesOffres: Story = { name: 'Mes offres d\'emploi', render: story({ nom: 'offres' }) }
export const Creer: Story = { name: 'Créer une offre', render: story({ nom: 'creation' }) }
export const Rediger: Story = { name: 'Formulaire en étapes (brouillon)', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }) }
export const MetierColonnes: Story = { name: 'Le métier (compétences en deux colonnes)', render: story({ nom: 'rediger', id: 'OFF-2026-0145', etape: 1 }) }
export const Brouillon: Story = { name: 'Offre en préparation complète', render: story({ nom: 'offre', id: 'OFF-2026-0145' }) }
export const Publier: Story = { name: 'Publier une offre', render: story({ nom: 'rediger', id: 'OFF-2026-0145', etape: 8 }) }
export const Publiee: Story = { name: 'Offre publiée', render: story({ nom: 'offre', id: 'OFF-2026-0131' }) }
export const FinProche: Story = { name: 'Offre publiée (fin proche)', render: story({ nom: 'offre', id: 'OFF-2026-0118' }) }
export const Depubliee: Story = { name: 'Publication terminée', render: story({ nom: 'offre', id: 'OFF-2026-0122' }) }
export const Duplication: Story = { name: 'Offre issue d\'une duplication', render: story({ nom: 'offre', id: 'OFF-2026-0156' }) }
// Offres téléversées (#2931, 30/12/2026) : modifiables si l'organisme utilise l'ATS (ingestion), en lecture seule sinon (diffusion).
export const Televersee: Story = { name: 'Offre téléversée (organisme qui utilise l\'ATS)', render: story({ nom: 'offre', id: 'OFF-2026-0112' }) }
export const TeleverseeHorsAts: Story = { name: 'Offre téléversée (organisme sans ATS)', render: story({ nom: 'offre', id: 'OFF-2026-0112' }, true, { organismeAts: false }) }
export const MesOffresHorsAts: Story = { name: 'Mes offres d\'emploi (organisme sans ATS)', render: story({ nom: 'offres' }, true, { organismeAts: false }) }
export const Recrutements: Story = { name: 'Mes recrutements', render: story({ nom: 'recrutements' }) }
export const Parametres: Story = { name: 'Paramètres de l\'organisme', render: story({ nom: 'parametres' }) }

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
  name: 'Paramètres : rôle d\'un agent',
  render: story({ nom: 'parametres' }),
  ...ouvrirDroits('Julien Lefèvre'),
}

export const OngletRecrutement: Story = { name: 'Offre en ligne : onglet Recrutement', render: story({ nom: 'offre', id: 'OFF-2026-0131', section: 'recrutement' }) }

const droitsJeanne = ouvrirDroits('Jeanne Dupont')
export const EquipeDroits: Story = {
  name: 'Équipe d\'un recrutement : rôle et étiquette',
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
