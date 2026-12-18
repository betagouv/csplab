<script setup lang="ts">
import type { OrganismeTabKey } from '../constants/organisme'
import type { CspBreadcrumbItem } from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import type { AuthorizedAction } from '@/utils/authorizedActions'
import { computed } from 'vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import CspPageContainer from '@/components/layout/CspPageContainer/CspPageContainer.vue'
import CspPageHeader from '@/components/layout/CspPageHeader/CspPageHeader.vue'
import { tabItems } from '@/composables/navigation/tabs'
import { useRouteTab } from '@/composables/navigation/useRouteTab'
import { useDocumentTitle } from '@/composables/ui/useDocumentTitle'
import { homeBreadcrumbItem } from '@/router/breadcrumb'
import { ORGANISME_TAB_ROUTE_NAMES } from '@/router/names'
import { useRouteOrganisme } from '@/stores/routeOrganisme'
import ForbiddenView from '@/views/ForbiddenView.vue'
import NotFoundView from '@/views/NotFoundView.vue'
import { useOrganismeDetail } from '../composables/useOrganismeDetail'
import { ORGANISME_TAB_ICONS, ORGANISME_TAB_LABELS } from '../constants/organisme'

const props = defineProps<{
  organismeUuid: string
}>()

const { organisme, notFound } = useOrganismeDetail(() => props.organismeUuid)

const TITLE = 'Paramètres de l\'organisme'

const breadcrumb = computed<CspBreadcrumbItem[]>(() => [
  homeBreadcrumbItem(props.organismeUuid),
  { label: TITLE },
])

const { canOnOrganisme, actionsPending } = useRouteOrganisme()

const RESTRICTED_TABS: Partial<Record<OrganismeTabKey, AuthorizedAction>> = {
  historique: 'list_organisme_logs',
}

function canOpenTab(tab: OrganismeTabKey): boolean {
  const action = RESTRICTED_TABS[tab]
  return !action || canOnOrganisme(action)
}

const TABS = tabItems(ORGANISME_TAB_LABELS, ORGANISME_TAB_ICONS)
const tabs = computed(() => TABS.filter(tab => canOpenTab(tab.value)))

const activeTab = useRouteTab<OrganismeTabKey>(ORGANISME_TAB_ROUTE_NAMES, 'membres')

const tabForbidden = computed(() => !actionsPending.value && !canOpenTab(activeTab.value))

useDocumentTitle(() => ORGANISME_TAB_LABELS[activeTab.value], () => organisme.value?.nom)

const metaItems = computed<CspMetaItem[]>(() =>
  organisme.value
    ? [{ icon: 'ri:government-line', label: organisme.value.nom, srLabel: 'Organisme' }]
    : [],
)
</script>

<template>
  <NotFoundView v-if="notFound" />
  <ForbiddenView v-else-if="tabForbidden" />
  <template v-else>
    <CspPageHeader
      :title="TITLE"
      :breadcrumb="breadcrumb"
    >
      <template #subtitle>
        <CspMetaList :items="metaItems" />
      </template>
    </CspPageHeader>
    <CspPageContainer
      v-model:active-tab="activeTab"
      :tabs="tabs"
    >
      <template #tab>
        <router-view :key="organismeUuid" />
      </template>
    </CspPageContainer>
  </template>
</template>
