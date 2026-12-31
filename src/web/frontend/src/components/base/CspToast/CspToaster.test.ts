import { fireEvent, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { nextTick } from 'vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import { useToast } from '@/composables/ui/useToast'
import { setupUser, withToaster } from '@/test/render'
import CspToaster from './CspToaster.vue'

describe('cspToaster', () => {
  it('runs the toast action and closes the toast', async () => {
    const user = setupUser()
    const onSelect = vi.fn()
    useToast().addToast({ title: 'Élément déplacé', action: { label: 'Annuler', onSelect } })
    render(CspToaster)

    await user.click(await screen.findByRole('button', { name: 'Annuler' }))

    expect(onSelect).toHaveBeenCalledOnce()
    await vi.waitFor(() => expect(screen.queryByRole('heading', { name: 'Élément déplacé' })).not.toBeInTheDocument())
  })

  it('announces a toast and gives it the keyboard focus while a modal drawer is open', async () => {
    const user = setupUser()
    render(withToaster(CspDrawer, { open: true, title: 'Détail' }))
    await screen.findByRole('dialog', { name: 'Détail' })
    useToast().addToast({ title: 'Élément déplacé', action: { label: 'Annuler', onSelect: () => {} } })

    expect(await screen.findByRole('alert')).toHaveTextContent('Élément déplacé')
    await user.keyboard('{F8}{Tab}{Tab}')
    expect(screen.getByRole('button', { name: 'Annuler' })).toHaveFocus()
    await user.keyboard('{Tab}{Tab}')
    expect(screen.getByRole('button', { name: 'Fermer' })).toHaveFocus()
  })

  describe('on Escape while a modal drawer is open', () => {
    async function renderToastOverDrawer() {
      const user = setupUser()
      render(withToaster(CspDrawer, { defaultOpen: true, title: 'Détail' }))
      await screen.findByRole('dialog', { name: 'Détail' })
      useToast().addToast({ title: 'Élément déplacé', action: { label: 'Annuler', onSelect: () => {} } })
      await screen.findByRole('heading', { name: 'Élément déplacé' })
      return user
    }

    it('closes only the toast when it has the focus', async () => {
      const user = await renderToastOverDrawer()

      await user.keyboard('{F8}{Tab}{Tab}{Escape}')

      await vi.waitFor(() => expect(screen.queryByRole('heading', { name: 'Élément déplacé' })).not.toBeInTheDocument())
      expect(screen.getByRole('dialog', { name: 'Détail' })).toBeInTheDocument()
    })

    it('closes nothing when the toast list has the focus', async () => {
      const user = await renderToastOverDrawer()

      await user.keyboard('{F8}{Escape}')
      await nextTick()

      expect(screen.getByRole('dialog', { name: 'Détail' })).toBeInTheDocument()
      expect(screen.getByRole('heading', { name: 'Élément déplacé' })).toBeInTheDocument()
    })

    it('closes only the drawer when it has the focus', async () => {
      const user = await renderToastOverDrawer()

      await user.keyboard('{Escape}')

      await vi.waitFor(() => expect(screen.queryByRole('dialog', { name: 'Détail' })).not.toBeInTheDocument())
      expect(screen.getByRole('heading', { name: 'Élément déplacé' })).toBeInTheDocument()
    })
  })

  describe('with a toast under the pointer', () => {
    beforeEach(() => vi.useFakeTimers())
    afterEach(() => vi.useRealTimers())

    async function renderHoveredToast() {
      const id = useToast().addToast({ title: 'Premier', action: { label: 'Annuler', onSelect: () => {} } })
      render(CspToaster)
      await nextTick()
      await fireEvent.pointerMove(screen.getByRole('list'))
      return id
    }

    // Safari gives no focus to a clicked button, so user.click would hide the paused countdown.
    it('closes the next toast on time once the first one is clicked in Safari', async () => {
      await renderHoveredToast()
      await fireEvent.click(screen.getByRole('button', { name: 'Annuler' }))
      await nextTick()

      useToast().addToast({ title: 'Second', duration: 1000 })
      await vi.advanceTimersByTimeAsync(900)
      expect(screen.getByRole('heading', { name: 'Second' })).toBeInTheDocument()
      await vi.advanceTimersByTimeAsync(100)

      expect(screen.queryByRole('heading', { name: 'Second' })).not.toBeInTheDocument()
    })

    it('closes the toast that replaces it once the pointer leaves', async () => {
      const { addToast, dismissToast } = useToast()
      dismissToast(await renderHoveredToast())
      addToast({ title: 'Second', duration: 1000 })
      await vi.advanceTimersByTimeAsync(5000)
      expect(screen.getByRole('heading', { name: 'Second' })).toBeInTheDocument()

      await fireEvent.pointerLeave(screen.getByRole('list'))
      await vi.advanceTimersByTimeAsync(1000)

      expect(screen.queryByRole('heading', { name: 'Second' })).not.toBeInTheDocument()
    })
  })
})
