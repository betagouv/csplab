import type { StoryObj } from '@storybook/vue3-vite'
import AtsApp from './variants/mvp/AtsApp.vue'
import { choixRole } from './vraie-app/equipe'

// Création manuelle des offres, parcours SANS autorisation (MVP) : brouillon → en ligne → hors ligne (en pause ou publication terminée).
// D'après le doc « Création manuelle des offres ». Le proto « ATS — fiches de poste et offres » (avec validation)
// reste à côté. Données fictives, conservées pendant la session.
const meta = {
  title: 'Prototypes/Offres sans autorisation (MVP)',
  id: 'prototypes-offre-mvp',
  parameters: {
    layout: 'fullscreen',
    docs: {
      description: {
        component: 'Organisme sans circuit d\'autorisation. « Créer une offre » ouvre le formulaire vide, « Dupliquer » (menu « … ») '
          + 'le formulaire pré-rempli. Formulaire en 9 étapes, en trois parties : annonce visible du candidat (le poste, le cadre du recrutement, le métier, '
          + 'le profil recherché, l\'environnement de travail) paramétrage des candidatures (formulaire, documents) et diffusion de l\'offre (publication, multidiffusion). Publier met l\'offre en ligne '
          + 'et ouvre sa page sur l\'onglet « Recrutement », avec un bandeau pour paramétrer le recrutement. Page de l\'offre en blocs modifiables un par un. '
          + 'Hypothèses : NOTES.md.',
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
    template: '<AtsApp :depart="depart" :publier="publier" v-bind="options" />',
  })
}

export const MesOffres: Story = { name: '1. Mes offres d\'emploi', render: story({ nom: 'offres' }) }
export const Creer: Story = { name: '2. Créer une offre — formulaire vide en étapes', render: story({ nom: 'creation' }) }
// Test (Alice, 10/12/2026) : bloc de suivi des étapes allégé, une ligne par étape, sur une offre en cours pour voir les états.
export const NavAllegee: Story = { name: '2 ter. Test — suivi des étapes allégé', render: story({ nom: 'rediger', id: 'OFF-2026-0151' }, true, { navAllegee: true }) }
// Parcours principal retenu (Alice, 10/12/2026) : la story 2 et l'affichage 3 bis des compétences. Les variantes
// « 2 bis » (étapes en entonnoir) et « 3 ter » (compétences en étiquettes) sont retirées de la liste.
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

// Liens directs vers un tiroir « Modifier le rôle » (Alice, 02/12/2026), pour les diapositives : à
// l'ouverture, la story ouvre le menu « … » d'une personne puis « Modifier le rôle », au clavier comme le
// ferait une personne (le menu ne s'ouvre pas sur un simple clic programmé). Le menu de gauche est replié pour laisser
// la place au tiroir : l'état est lu au montage, puis on remet celui d'avant pour ne pas changer les autres stories.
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
// LinkedIn désactivé par l'organisme : la ligne reste, grisée (retour PO, 01/12/2026).
export const SansLinkedin: Story = { name: '13. Multidiffusion — LinkedIn désactivé par l\'organisme', render: story({ nom: 'rediger', id: 'OFF-2026-0145', etape: 9 }, true, { sansLinkedin: true }) }
// Onglet « Recrutement » de la page de l'offre : chiffres et accès rapides (retour PO, 01/12/2026, piste à tester).
export const OngletRecrutement: Story = { name: '14. Offre en ligne — onglet Recrutement', render: story({ nom: 'offre', id: 'OFF-2026-0131', section: 'recrutement' }) }

export const EquipeRoles: Story = {
  name: '14 bis. Équipe d\'un recrutement — modifier les droits d\'accès et l\'étiquette',
  render: story({ nom: 'recrutement', id: 'OFF-2026-0131', vue: 'equipe' }),
  ...ouvrirDroits('Jeanne Dupont'),
}

// Ticket betagouv/csplab#1888 : le même panneau, avec les boutons radio de l'application au lieu du tableau comparatif.
const droitsJeanne = ouvrirDroits('Jeanne Dupont')
export const EquipeDroits: Story = {
  name: '14 quater. Équipe d\'un recrutement — droits d\'accès et étiquette, panneau existant (ticket 1888)',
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

// Kanban des candidatures d'un recrutement, menu de gauche replié, pour la diapositive « Ce que voit le candidat »
// (Alice, 02/12/2026). Depuis, le pied de colonne « Statut visible par le candidat » est retiré du proto (voir NOTES.md).
export const RecrutementKanban: Story = {
  name: '14 ter. Recrutement — kanban des candidatures',
  render: story({ nom: 'recrutement', id: 'OFF-2026-0131' }),
  beforeEach: replierMenu,
  play: async () => {
    await attendre(() => document.querySelector('[role="tablist"]'))
    remettreMenu()
  },
}

// Clôture d'un recrutement, parcours D (Alice, 04/12/2026, ticket betagouv/csplab#2455) : un candidat retenu (les candidatures
// en cours passeront en refus), ou aucun et une publication terminée (elles resteront à leur étape).
export const ClotureAvecRetenu: Story = { name: '15. Clore un recrutement — un candidat retenu', render: story({ nom: 'recrutement', id: 'OFF-2026-0131' }) }
export const ClotureSansRetenu: Story = { name: '15 bis. Clore un recrutement — publication terminée, personne de retenu', render: story({ nom: 'recrutement', id: 'OFF-2026-0122' }) }
