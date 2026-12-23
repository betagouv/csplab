import { nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useFiltersButtonFocus } from './useCandidaturesToolbar'

export function useCandidatureLinkFocus(): void {
  const route = useRoute()
  const focusFiltersButton = useFiltersButtonFocus()

  watch(() => route.params.candidatureUuid, async (current, previous) => {
    if (current || typeof previous !== 'string') {
      return
    }
    await nextTick()
    const link = document.querySelector<HTMLElement>(`a[data-candidature-uuid="${previous}"]`)
    if (link) {
      link.focus()
    }
    else {
      focusFiltersButton()
    }
  })
}
