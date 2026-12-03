import { render, screen } from '@testing-library/vue'
import { describe, expect, it } from 'vitest'
import { defineComponent, h, nextTick, ref } from 'vue'
import CspDialog from './CspDialog.vue'

describe('cspDialog', () => {
  it('names its close button in French by default', async () => {
    render(CspDialog, { props: { open: true, title: 'Titre' } })
    await nextTick()

    expect(screen.getByRole('button', { name: 'Fermer' })).toBeInTheDocument()
  })

  it('is described by its description', async () => {
    render(CspDialog, { props: { open: true, title: 'Titre', description: 'Texte de description' } })
    await nextTick()

    expect(screen.getByRole('dialog')).toHaveAccessibleDescription('Texte de description')
  })

  it('has no accessible description without a description', async () => {
    render(CspDialog, { props: { open: true, title: 'Titre' } })
    await nextTick()

    expect(screen.getByRole('dialog')).not.toHaveAttribute('aria-describedby')
  })

  it('drops its description when the description slot goes away', async () => {
    const described = ref(true)
    render(defineComponent({
      setup: () => () => h(CspDialog, { open: true, title: 'Titre' }, described.value ? { description: () => 'Texte de description' } : {}),
    }))
    await nextTick()
    expect(screen.getByRole('dialog')).toHaveAccessibleDescription('Texte de description')

    described.value = false
    await nextTick()

    expect(screen.getByRole('dialog')).not.toHaveAttribute('aria-describedby')
  })
})
