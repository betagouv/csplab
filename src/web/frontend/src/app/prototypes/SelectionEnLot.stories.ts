import type { Meta, StoryObj } from '@storybook/vue3-vite'
import { expect, userEvent, within } from 'storybook/test'
import App from '@/app/App.vue'
import { KANBAN_ROUTE, kanbanHandlers } from './selectionEnLot'

const RECEPTION = 'Sélectionner la colonne Réception des candidatures'

const meta = {
  title: 'Prototypes/Sélection en lot',
  component: App,
  parameters: {
    layout: 'fullscreen',
    appRoute: KANBAN_ROUTE,
    apiHandlers: kanbanHandlers,
    docs: {
      description: {
        component: 'Kanban d’un recrutement rendu par sa route, avec des candidatures de démonstration. Le script de chaque story fait la sélection et ouvre le panneau. Un changement d’étape déplace les cartes jusqu’au rechargement de la story.',
      },
    },
  },
} satisfies Meta<typeof App>

export default meta

type Story = StoryObj<typeof meta>

type Canvas = ReturnType<typeof within>

// CspCheckbox exposes both its reka button and its hidden native input as checkboxes.
async function clickCheckbox(canvas: Canvas, name: string) {
  const [checkbox] = await canvas.findAllByRole('checkbox', { name }, { timeout: 5000 })
  await userEvent.click(checkbox)
}

async function openChangerEtape(canvas: Canvas) {
  await userEvent.click(await canvas.findByRole('button', { name: 'Changer d\'étape' }))
  await expect(await within(document.body).findByRole('dialog')).toBeVisible()
}

export const Kanban: Story = {}

export const CardSelected: Story = {
  name: 'Une carte cochée',
  play: async ({ canvasElement }) => {
    await clickCheckbox(within(canvasElement), 'Sélectionner Thomas Leroy')
  },
}

export const ColumnSelected: Story = {
  name: 'Colonne cochée',
  play: async ({ canvasElement }) => {
    await clickCheckbox(within(canvasElement), RECEPTION)
  },
}

export const CardRemoved: Story = {
  name: 'Colonne cochée, une candidature retirée',
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement)
    await clickCheckbox(canvas, RECEPTION)
    await clickCheckbox(canvas, 'Sélectionner Thomas Leroy')
  },
}

export const ChangerEtape: Story = {
  name: 'Panneau Changer d’étape',
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement)
    await clickCheckbox(canvas, RECEPTION)
    await clickCheckbox(canvas, 'Sélectionner Thomas Leroy')
    await openChangerEtape(canvas)
  },
}
