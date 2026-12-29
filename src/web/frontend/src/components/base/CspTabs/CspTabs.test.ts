import { render, screen, within } from '@testing-library/vue'
import { describe, expect, it, vi } from 'vitest'
import { defineComponent, h, onMounted } from 'vue'
import { setupUser } from '@/test/render'
import CspTabs from './CspTabs.vue'
import CspTabsList from './CspTabsList.vue'
import CspTabsPanels from './CspTabsPanels.vue'

const CspIconStub = defineComponent({
  name: 'CspIcon',
  props: { name: { type: String, required: true } },
  setup: props => () => h('i', { 'class': 'csp-icon', 'data-icon': props.name }),
})

const global = { stubs: { CspIcon: CspIconStub } }

const TABS = [
  { value: 'a', label: 'Onglet A' },
  { value: 'b', label: 'Onglet B' },
]

function mockActiveTabOutOfRow() {
  return vi.spyOn(Element.prototype, 'getBoundingClientRect').mockImplementation(function (this: Element) {
    return { left: 0, right: this.getAttribute('data-state') === 'active' ? 300 : 200 } as DOMRect
  })
}

describe('cspTabs', () => {
  it('renders one tab per item and the active panel', () => {
    render(CspTabs, {
      props: { tabs: TABS, defaultValue: 'a' },
      slots: { a: () => 'Contenu A', b: () => 'Contenu B' },
      global,
    })

    expect(screen.getAllByRole('tab').map(tab => tab.textContent?.trim())).toEqual(['Onglet A', 'Onglet B'])
    expect(screen.getByRole('tabpanel')).toHaveTextContent('Contenu A')
  })

  it('scrolls the row to the active tab on mount', async () => {
    const rect = mockActiveTabOutOfRow()
    render(CspTabs, { props: { tabs: TABS, defaultValue: 'b' }, global })

    await vi.waitFor(() => expect(screen.getByRole('tablist').scrollLeft).toBe(100))
    rect.mockRestore()
  })

  it('scrolls the row to the active tab once it is added', async () => {
    const rect = mockActiveTabOutOfRow()
    const { rerender } = render(CspTabs, { props: { tabs: TABS.slice(0, 1), modelValue: 'b' }, global })
    await document.fonts.ready
    await rerender({ tabs: TABS })

    await vi.waitFor(() => expect(screen.getByRole('tablist').scrollLeft).toBe(100))
    rect.mockRestore()
  })

  it('scrolls the row again when the active tab gets an indicator', async () => {
    const rect = mockActiveTabOutOfRow()
    const { rerender } = render(CspTabs, { props: { tabs: TABS, modelValue: 'b' }, global })
    const row = screen.getByRole('tablist')
    await vi.waitFor(() => expect(row.scrollLeft).toBe(100))
    await rerender({ tabs: TABS.map(tab => ({ ...tab, indicator: 'Non lu' })) })

    await vi.waitFor(() => expect(row.scrollLeft).toBe(200))
    rect.mockRestore()
  })

  it('scrolls the row to the tab that becomes active', async () => {
    const { rerender } = render(CspTabs, { props: { tabs: TABS, modelValue: 'a' }, global })
    await document.fonts.ready
    const rect = mockActiveTabOutOfRow()
    await rerender({ modelValue: 'b' })

    await vi.waitFor(() => expect(screen.getByRole('tablist').scrollLeft).toBe(100))
    rect.mockRestore()
  })

  it('scrolls the row to the tab that gets the focus', async () => {
    render(CspTabs, { props: { tabs: TABS, defaultValue: 'a', activationMode: 'manual' }, global })
    await document.fonts.ready
    const focusedTab = screen.getByRole('tab', { name: 'Onglet B' })
    const rect = vi.spyOn(focusedTab, 'getBoundingClientRect').mockReturnValue({ left: -50, right: 0 } as DOMRect)
    const row = screen.getByRole('tablist')
    row.scrollLeft = 80
    focusedTab.focus()

    expect(row.scrollLeft).toBe(30)
    rect.mockRestore()
  })

  it('keeps the focused tab in view when another tab is active and an indicator arrives', async () => {
    const { rerender } = render(CspTabs, { props: { tabs: TABS, modelValue: 'a', activationMode: 'manual' }, global })
    await document.fonts.ready
    screen.getByRole('tab', { name: 'Onglet B' }).focus()
    const rect = mockActiveTabOutOfRow()
    await rerender({ tabs: TABS.map(tab => ({ ...tab, indicator: 'Non lu' })) })
    await new Promise(resolve => setTimeout(resolve))

    expect(screen.getByRole('tablist').scrollLeft).toBe(0)
    rect.mockRestore()
  })

  it('shares the active tab between a detached list and panels', () => {
    render(
      defineComponent({
        setup() {
          return () =>
            h(CspTabs, { defaultValue: 'a' }, () => [
              h('header', [h(CspTabsList, { tabs: TABS })]),
              h('main', [h(CspTabsPanels, { tabs: TABS }, { a: () => 'Contenu A', b: () => 'Contenu B' })]),
            ])
        },
      }),
      { global },
    )

    const header = within(screen.getByRole('banner'))
    const main = within(screen.getByRole('main'))
    expect(header.getByRole('tab', { name: 'Onglet A', selected: true })).toBeInTheDocument()
    expect(main.getByRole('tabpanel')).toHaveTextContent('Contenu A')
  })

  it('keeps a shared panel mounted and controlled by the selected tab', async () => {
    let mounts = 0
    const SharedContent = defineComponent({
      setup() {
        onMounted(() => {
          mounts++
        })
        return () => 'Contenu partagé'
      },
    })
    const user = setupUser()
    render(
      defineComponent({
        setup() {
          return () =>
            h(CspTabs, { defaultValue: 'a' }, () => [
              h(CspTabsList, { tabs: TABS }),
              h(CspTabsPanels, { tabs: TABS }, { default: () => h(SharedContent) }),
            ])
        },
      }),
      { global },
    )

    await user.click(screen.getByRole('tab', { name: 'Onglet B' }))

    expect(screen.getByRole('tab', { name: 'Onglet B', selected: true })).toHaveAttribute('aria-controls', screen.getByRole('tabpanel').id)
    expect(mounts).toBe(1)
  })
})
