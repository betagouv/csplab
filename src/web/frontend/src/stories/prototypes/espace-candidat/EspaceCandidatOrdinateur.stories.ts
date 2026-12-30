import type { Meta, StoryObj } from '@storybook/vue3-vite'
import BasculeBarre from './shared/BasculeBarre.vue'
import EspaceSuivi from './variants/suivi/EspaceSuivi.vue'

// Écrans de l'espace candidat, séparés entre ordinateur et téléphone (demande d'Alice, 21/12/2026).
const meta = {
  title: 'Prototypes/Espace candidat/Ordinateur',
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
        component: 'Espace candidat sur ordinateur : accueil du site, offre, candidature en modale, suivi des opportunités avec la candidature en panneau, profil. Données fictives, remises à zéro à chaque ouverture. Voir NOTES.md.',
      },
    },
  },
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

// Proto complet : accueil du site, offre, « Postuler » en modale (coordonnées FranceConnect,
// documents, questions, récapitulatif), suivi des opportunités avec la candidature en panneau, profil.
export const ProtoComplet: Story = {
  name: 'Proto complet',
  args: { connecte: false },
}

// Les trois états du bouton « Postuler » de l'offre (Alice, 21/12/2026).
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

// Suivi des opportunités, la candidature en panneau. Sur une carte, le haut ouvre l'onglet
// Offre, « conversation non lue » l'onglet Messages.
export const Suivi: Story = {
  name: 'Suivi des opportunités',
}

export const CandidatureOffre: Story = {
  name: 'Candidature en panneau — Offre',
  args: { candidature: 'instructeur-gironde', onglet: 'offre' },
}

export const CandidatureDocuments: Story = {
  name: 'Candidature en panneau — Documents',
  args: { candidature: 'instructeur-gironde', onglet: 'documents' },
}

export const CandidatureMessages: Story = {
  name: 'Candidature en panneau — Messages',
  args: { candidature: 'instructeur-gironde', onglet: 'messages' },
}
