import { screen } from '@testing-library/vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent, h } from 'vue'
import { provideSidebar } from '@/composables/ui/useSidebar'
import { createLocalStorageMock, createMediaQueryMock } from '@/test/browser'
import { renderWithApp } from '@/test/render'
import CspSidebar from './CspSidebar.vue'

const MobileOpenSidebar = defineComponent({
  setup() {
    provideSidebar({ persistState: false }).setMobileOpen(true)
    return () => h(CspSidebar)
  },
})

describe('cspSidebar', () => {
  beforeEach(() => {
    vi.stubGlobal('localStorage', createLocalStorageMock())
    vi.stubGlobal('matchMedia', () => createMediaQueryMock(true))
  })

  it('names the mobile menu with its title', async () => {
    await renderWithApp(MobileOpenSidebar)

    expect(await screen.findByRole('dialog', { name: 'Menu de navigation' })).toBeInTheDocument()
  })

  it('has no accessible description on the mobile menu', async () => {
    await renderWithApp(MobileOpenSidebar)

    expect(await screen.findByRole('dialog')).not.toHaveAttribute('aria-describedby')
  })
})
