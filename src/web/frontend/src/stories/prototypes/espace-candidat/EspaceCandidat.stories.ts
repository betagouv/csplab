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
    depart: { control: false },
    modeCandidature: { control: 'inline-radio', options: ['plateforme', 'site', 'mail'] },
  },
} satisfies Meta<typeof EspaceSuivi>

export default meta
type Story = StoryObj<typeof meta>

const telephone = { viewport: { value: 'telephone', isRotated: false } }

// Proto complet de l'espace candidat (demande d'Alice, 19/12/2026), à ouvrir en plein écran.
// Parcours : accueil du site, offre, « Postuler » en modale (coordonnées FranceConnect, documents,
// questions, récapitulatif), suivi des opportunités avec la candidature en panneau, profil.
export const ProtoComplet: Story = {
  name: 'Proto complet',
  args: { connecte: false },
}

export const ProtoCompletTelephone: Story = {
  name: 'Proto complet (téléphone)',
  args: { connecte: false },
  globals: telephone,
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

// Suivi des opportunités, la candidature en panneau (seule version gardée, Alice 21/12/2026).
// Sur une carte, le haut ouvre l'onglet Offre, « conversation non lue » l'onglet Messages.
export const Suivi: Story = {
  name: 'Suivi des opportunités',
}

export const SuiviTelephone: Story = {
  name: 'Suivi des opportunités (téléphone)',
  globals: telephone,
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

export const CandidatureTelephone: Story = {
  name: 'Candidature (téléphone)',
  args: { candidature: 'instructeur-gironde', onglet: 'offre' },
  globals: telephone,
}

export const ConversationTelephone: Story = {
  name: 'Conversation non lue (téléphone)',
  args: { candidature: 'instructeur-gironde', conversation: 'entretien' },
  globals: telephone,
}
