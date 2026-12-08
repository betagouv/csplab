<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : copie de la page du recrutement de l'application (RecrutementView) */
import type { CspBreadcrumbItem } from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
// Copie utilisée en A1 bis seulement : quand le panneau d'une candidature est ouvert depuis l'onglet « Grille de
// sélection », son onglet (Évaluation, Notes…) écrase celui de la page ; on retrouve donc l'onglet de la page dans les
// routes traversées. À l'intégration : deux clés de méta distinctes (onglet de page, onglet de panneau).
import type { RecrutementDetailTabKey } from '@/features/recrutements/constants/recrutement'
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { isHttpStatus } from '@/api/errors'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import CspPageContainer from '@/components/layout/CspPageContainer/CspPageContainer.vue'
import CspPageHeader from '@/components/layout/CspPageHeader/CspPageHeader.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { tabItems } from '@/composables/navigation/tabs'
import { useRouteTab } from '@/composables/navigation/useRouteTab'
import { useDocumentTitle } from '@/composables/ui/useDocumentTitle'
import { useRecrutementDetail } from '@/features/recrutements/composables/useRecrutementDetail'
import { RECRUTEMENT_DETAIL_TAB_ICONS, RECRUTEMENT_DETAIL_TAB_LABELS } from '@/features/recrutements/constants/recrutement'
import { formatRecrutementMeta } from '@/features/recrutements/format'
import { homeBreadcrumbItem, recrutementsBreadcrumbItem } from '@/router/breadcrumb'
import { RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES, RECRUTEMENT_ETAPES_ROUTE_NAME, recrutementsListLocation } from '@/router/names'
import { can } from '@/utils/authorizedActions'
import ForbiddenView from '@/views/ForbiddenView.vue'

const props = defineProps<{
  organismeUuid: string
  recrutementUuid: string
}>()
const router = useRouter()
const { recrutementDetail, intitule, pending: pendingDetail, error } = useRecrutementDetail(() => props)

const showTitleSkeleton = useMinimumPending(
  computed(() => pendingDetail.value && !intitule.value),
)
const showSubtitleSkeleton = useMinimumPending(
  computed(() => pendingDetail.value && !recrutementDetail.value),
)

const recrutementsListLink = computed(() => recrutementsListLocation(props.organismeUuid, recrutementDetail.value?.archive))

const title = computed(() => intitule.value ?? 'Candidatures')

const breadcrumb = computed<CspBreadcrumbItem[]>(() => [
  homeBreadcrumbItem(props.organismeUuid),
  recrutementsBreadcrumbItem(props.organismeUuid, recrutementDetail.value?.archive),
  ...(intitule.value ? [{ label: intitule.value }] : []),
])

const metaItems = computed(() =>
  recrutementDetail.value ? formatRecrutementMeta(recrutementDetail.value) : [],
)

const canListEquipe = computed(() =>
  can(recrutementDetail.value?.authorized_actions, 'list_recrutement_agents'),
)

const TABS = tabItems(RECRUTEMENT_DETAIL_TAB_LABELS, RECRUTEMENT_DETAIL_TAB_ICONS)
const visibleTabs = computed(() =>
  canListEquipe.value ? TABS : TABS.filter(tab => tab.value !== 'equipe'),
)
const ongletRoute = useRouteTab<RecrutementDetailTabKey>(RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES, 'candidatures')
const route = useRoute()
const activeTab = computed({
  get: () => (route.matched.some(r => r.meta.tab === 'selection') ? 'selection' as RecrutementDetailTabKey : ongletRoute.value),
  set: (onglet: RecrutementDetailTabKey) => {
    ongletRoute.value = onglet
  },
})

useDocumentTitle(() => RECRUTEMENT_DETAIL_TAB_LABELS[activeTab.value], intitule)

const equipeForbidden = computed(() =>
  activeTab.value === 'equipe' && Boolean(recrutementDetail.value) && !canListEquipe.value,
)

const forbidden = computed(() => isHttpStatus(error.value, 403) || equipeForbidden.value)

const canCustomizeEtapes = computed(() =>
  can(recrutementDetail.value?.authorized_actions, 'update_recrutement_etapes'),
)

const headerMenuSections = [{
  items: [{
    label: 'Personnaliser les étapes de recrutement',
    icon: 'ri:table-line',
    onSelect: () => router.push({
      name: RECRUTEMENT_ETAPES_ROUTE_NAME,
      params: { organismeUuid: props.organismeUuid, recrutementUuid: props.recrutementUuid },
    }),
  }],
}]
</script>

<template>
  <ForbiddenView v-if="forbidden" />
  <template v-else>
    <CspPageHeader
      :breadcrumb="breadcrumb"
      :title="title"
      :back-link="{ to: recrutementsListLink, label: 'Retour aux recrutements' }"
      :show-title-skeleton="showTitleSkeleton"
      :show-subtitle-skeleton="showSubtitleSkeleton"
    >
      <template
        v-if="canCustomizeEtapes"
        #actions
      >
        <CspDropdownMenu
          :sections="headerMenuSections"
          side="bottom"
          align="end"
        >
          <template #trigger>
            <CspButton
              icon="ri:more-fill"
              variant="tertiary"
              size="sm"
              aria-label="Actions sur le recrutement"
            />
          </template>
        </CspDropdownMenu>
      </template>
      <template #subtitle>
        <CspMetaList :items="metaItems" />
      </template>
    </CspPageHeader>
    <CspPageContainer
      v-model:active-tab="activeTab"
      fill
      width="full"
      :tabs="visibleTabs"
    >
      <template #tab>
        <router-view v-slot="{ Component }">
          <KeepAlive
            :key="recrutementUuid"
            include="CandidaturesTabView"
          >
            <component :is="Component" />
          </KeepAlive>
        </router-view>
      </template>
    </CspPageContainer>
  </template>
</template>
