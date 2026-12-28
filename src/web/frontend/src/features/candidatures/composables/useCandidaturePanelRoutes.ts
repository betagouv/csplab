import type { CandidatureParams, RecrutementParams } from '@/api/params'
import type { CandidaturesLayoutName } from '@/router/names'
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { CANDIDATURE_PANEL_ROUTE_NAMES, CANDIDATURES_LAYOUT_ROUTE_NAMES } from '@/router/names'

type CandidatureTarget = Pick<CandidatureParams, 'candidatureUuid'> & Partial<RecrutementParams>

export function useCandidaturePanelRoutes() {
  const route = useRoute()
  const router = useRouter()
  const layout = computed<CandidaturesLayoutName>(() => route.meta.candidaturesLayout ?? 'kanban')
  const names = computed(() => CANDIDATURE_PANEL_ROUTE_NAMES[layout.value])

  function openCandidature(params: CandidatureTarget): void {
    const navigate = route.params.candidatureUuid ? router.replace : router.push
    void navigate({ name: names.value.tabs.candidature, params: { ...params } })
  }

  return {
    layout,
    names,
    parentName: computed(() => CANDIDATURES_LAYOUT_ROUTE_NAMES[layout.value]),
    openCandidature,
  }
}
