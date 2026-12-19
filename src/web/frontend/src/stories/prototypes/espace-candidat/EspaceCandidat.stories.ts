import type { Meta, StoryObj } from '@storybook/vue3-vite'
import EspaceSuivi from './variants/suivi/EspaceSuivi.vue'

const meta = {
  title: 'Prototypes/Espace candidat/Écrans',
  component: EspaceSuivi,
  parameters: {
    layout: 'fullscreen',
    viewport: {
      options: {
        telephone: { name: 'Téléphone (maquettes)', styles: { width: '390px', height: '844px' }, type: 'mobile' },
      },
    },
    docs: {
      description: {
        component: 'Espace candidat repris des maquettes Figma, sur ordinateur et téléphone : liste, candidature, conversations. Données fictives, remises à zéro à chaque ouverture. Voir NOTES.md.',
      },
    },
  },
  argTypes: {
    candidature: { control: false },
    conversation: { control: false },
    miseEnPage: { control: false },
    onglet: { control: false },
    connecte: { control: false },
    formatCandidature: { control: 'inline-radio', options: ['page', 'panneau', 'modale'] },
  },
} satisfies Meta<typeof EspaceSuivi>

export default meta
type Story = StoryObj<typeof meta>

const telephone = { viewport: { value: 'telephone', isRotated: false } }

// Proto complet de l'espace candidat (demande d'Alice, 19/12/2026), à ouvrir en plein écran.
// Parcours : déconnecté sur une offre, « Mon espace candidat », connexion, puis le suivi
// avec la candidature en panneau. Connecté, le bouton devient le nom du candidat avec un menu.
export const ProtoComplet: Story = {
  name: 'Proto complet',
  args: { connecte: false, miseEnPage: 'onglets', formatCandidature: 'page' },
}

// Format de la candidature au clic sur « Postuler » (Alice, 19/12/2026) : à comparer.
export const ProtoCompletPostulerPanneau: Story = {
  name: 'Proto complet — postuler en panneau',
  args: { connecte: false, miseEnPage: 'onglets', formatCandidature: 'panneau' },
}

export const ProtoCompletPostulerModale: Story = {
  name: 'Proto complet — postuler en modale',
  args: { connecte: false, miseEnPage: 'onglets', formatCandidature: 'modale' },
}

export const ProtoCompletTelephone: Story = {
  name: 'Proto complet (téléphone)',
  args: { connecte: false, miseEnPage: 'onglets' },
  globals: { viewport: { value: 'telephone', isRotated: false } },
}

export const Suivi: Story = {
  name: 'Suivi des opportunités',
}

export const SuiviTelephone: Story = {
  name: 'Suivi des opportunités (téléphone)',
  globals: telephone,
}

export const Candidature: Story = {
  name: 'Candidature avec conversations',
  args: { candidature: 'instructeur-gironde' },
}

export const CandidatureTelephone: Story = {
  name: 'Candidature avec conversations (téléphone)',
  args: { candidature: 'instructeur-gironde' },
  globals: telephone,
}

export const CandidatureSansConversation: Story = {
  name: 'Candidature sans conversation',
  args: { candidature: 'instructeur-bordeaux' },
}

export const CandidatureSansConversationTelephone: Story = {
  name: 'Candidature sans conversation (téléphone)',
  args: { candidature: 'instructeur-bordeaux' },
  globals: telephone,
}

export const Conversation: Story = {
  name: 'Conversation non lue',
  args: { candidature: 'instructeur-gironde', conversation: 'entretien' },
}

export const ConversationTelephone: Story = {
  name: 'Conversation non lue (téléphone)',
  args: { candidature: 'instructeur-gironde', conversation: 'entretien' },
  globals: telephone,
}

// Projection « comme les pages de l'ATS » : titre, badge et métadonnées, onglets Offre, Documents, Messages.
// Sur ordinateur, elle s'ouvre dans un panneau par-dessus le suivi des opportunités.
export const SuiviPanneau: Story = {
  name: 'Suivi — candidature en panneau',
  args: { miseEnPage: 'onglets' },
}

export const CandidatureOnglets: Story = {
  name: 'Candidature en onglets — Offre',
  args: { candidature: 'instructeur-gironde', miseEnPage: 'onglets', onglet: 'offre' },
}

export const CandidatureOngletsDocuments: Story = {
  name: 'Candidature en onglets — Documents',
  args: { candidature: 'instructeur-gironde', miseEnPage: 'onglets', onglet: 'documents' },
}

export const CandidatureOngletsMessages: Story = {
  name: 'Candidature en onglets — Messages',
  args: { candidature: 'instructeur-gironde', miseEnPage: 'onglets', onglet: 'messages' },
}

export const CandidatureOngletsTelephone: Story = {
  name: 'Candidature en onglets (téléphone)',
  args: { candidature: 'instructeur-gironde', miseEnPage: 'onglets', onglet: 'offre' },
  globals: { viewport: { value: 'telephone', isRotated: false } },
}
