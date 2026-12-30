import type { Meta, StoryObj } from '@storybook/vue3-vite'
import BasculeBarre from './shared/BasculeBarre.vue'
import EspaceSuivi from './variants/suivi/EspaceSuivi.vue'

// Écrans de l'espace candidat, séparés entre ordinateur et téléphone (demande d'Alice, 21/12/2026).
const meta = {
  title: 'Prototypes/Espace candidat/Téléphone',
  component: EspaceSuivi,
  // Bandeau Ordinateur / Téléphone en haut de chaque écran (Alice, 30/12/2026).
  decorators: [(story, context) => ({
    components: { story, BasculeBarre },
    setup: () => ({ storyId: context.id }),
    template: '<BasculeBarre :story-id="storyId" /><story />',
  })],
  parameters: {
    layout: 'fullscreen',
    viewport: {
      options: {
        telephone: { name: 'Téléphone (maquettes)', styles: { width: '390px', height: '844px' }, type: 'mobile' },
      },
    },
    docs: {
      description: {
        component: 'Espace candidat sur téléphone (390 × 844, taille des maquettes) : mêmes parcours que sur ordinateur, candidature en pleine page. Données fictives, remises à zéro à chaque ouverture. Voir NOTES.md.',
      },
    },
  },
  globals: { viewport: { value: 'telephone', isRotated: false } },
  argTypes: {
    candidature: { control: false },
    conversation: { control: false },
    onglet: { control: false },
    connecte: { control: false },
    depart: { control: false },
    modeCandidature: { control: 'inline-radio', options: ['plateforme', 'site', 'mail'] },
  },
} satisfies Meta<typeof EspaceSuivi>

export default meta
type Story = StoryObj<typeof meta>

// Proto complet : mêmes étapes que sur ordinateur, la candidature en pleine page.
export const ProtoComplet: Story = {
  name: 'Proto complet',
  args: { connecte: false },
}

export const OffrePlateforme: Story = {
  name: 'Offre — postuler sur la plateforme',
  args: { connecte: false, depart: 'offre', modeCandidature: 'plateforme' },
}

export const OffreSiteTiers: Story = {
  name: 'Offre — postuler sur un site tiers',
  args: { connecte: false, depart: 'offre', modeCandidature: 'site' },
}

export const OffreMail: Story = {
  name: 'Offre — postuler par mail',
  args: { connecte: false, depart: 'offre', modeCandidature: 'mail' },
}

export const Suivi: Story = {
  name: 'Suivi des opportunités',
}

export const CandidatureOffre: Story = {
  name: 'Candidature — Offre',
  args: { candidature: 'instructeur-gironde', onglet: 'offre' },
}

export const CandidatureDocuments: Story = {
  name: 'Candidature — Documents',
  args: { candidature: 'instructeur-gironde', onglet: 'documents' },
}

export const CandidatureMessages: Story = {
  name: 'Candidature — Messages',
  args: { candidature: 'instructeur-gironde', onglet: 'messages' },
}

export const Conversation: Story = {
  name: 'Conversation non lue',
  args: { candidature: 'instructeur-gironde', conversation: 'entretien' },
}
