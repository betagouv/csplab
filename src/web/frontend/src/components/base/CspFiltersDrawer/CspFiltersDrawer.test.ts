import { render, screen } from '@testing-library/vue'
import { describe, expect, it } from 'vitest'
import { setupUser } from '@/test/render'
import CspFiltersDrawer from './CspFiltersDrawer.vue'

describe('cspFiltersDrawer', () => {
  it('emits apply, and reset only when there is something to reset', async () => {
    const user = setupUser()
    const { emitted, rerender } = render(CspFiltersDrawer, { props: { open: true, canReset: false } })

    await user.click(await screen.findByRole('button', { name: 'Appliquer les filtres' }))
    expect(emitted('apply')).toHaveLength(1)
    expect(screen.getByRole('button', { name: 'Réinitialiser' })).toBeDisabled()

    await rerender({ canReset: true })
    await user.click(screen.getByRole('button', { name: 'Réinitialiser' }))
    expect(emitted('reset')).toHaveLength(1)
  })
})
