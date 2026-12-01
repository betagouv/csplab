import { screen } from '@testing-library/vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent, h } from 'vue'
import { provideSidebar } from '@/composables/ui/useSidebar'
import { createLocalStorageMock } from '@/test/browser'
import { renderWithApp, setupUser } from '@/test/render'
import CspSidebarUser from './CspSidebarUser.vue'

function host(defaultExpanded: boolean, onLogout = () => {}) {
  return defineComponent({
    setup() {
      provideSidebar({ defaultExpanded, persistState: false })
      return () => h(CspSidebarUser, { name: 'Marie Dupont', onLogout })
    },
  })
}

describe('cspSidebarUser', () => {
  beforeEach(() => {
    vi.stubGlobal('localStorage', createLocalStorageMock())
  })

  it('names the account button after its visible text and describes it as the account', async () => {
    await renderWithApp(host(true))

    expect(screen.getByRole('button', { name: 'Marie Dupont' })).toHaveAccessibleDescription('Compte')
  })

  it('names the account button after the user name when the sidebar is collapsed', async () => {
    await renderWithApp(host(false))

    expect(screen.getByRole('button', { name: 'Marie Dupont' })).toBeInTheDocument()
  })

  it('emits logout when the user chooses to log out', async () => {
    const user = setupUser()
    const onLogout = vi.fn()

    await renderWithApp(host(true, onLogout))
    await user.click(screen.getByRole('button', { name: 'Marie Dupont' }))
    await user.click(await screen.findByRole('menuitem', { name: 'Se déconnecter' }))

    expect(onLogout).toHaveBeenCalledOnce()
  })
})
