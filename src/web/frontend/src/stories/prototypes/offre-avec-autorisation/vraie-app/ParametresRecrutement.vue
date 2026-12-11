<script setup lang="ts">
import type { CspBreadcrumbItem } from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import { computed } from 'vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import CspPageContainer from '@/components/layout/CspPageContainer/CspPageContainer.vue'
import CspPageHeader from '@/components/layout/CspPageHeader/CspPageHeader.vue'
import { tabItems } from '@/composables/navigation/tabs'
import { useRouteTab } from '@/composables/navigation/useRouteTab'
import { useDocumentTitle } from '@/composables/ui/useDocumentTitle'
// eslint-disable-next-line no-restricted-imports -- proto : intitulé du recrutement affiché dans l'en-tête
import { useRecrutementDetail } from '@/features/recrutements/composables/useRecrutementDetail'
import { homeBreadcrumbItem, recrutementsBreadcrumbItem } from '@/router/breadcrumb'
import { CANDIDATURES_LAYOUT_ROUTE_NAMES } from '@/router/names'
import { PARAMETRES_RECRUTEMENT_ROUTES } from './parametres-recrutement'

// « Paramètres du recrutement » (Alice, 03/12/2026) : même format que « Paramètres de l'organisme » (OrganismeView).
const props = defineProps<{ organismeUuid: string, recrutementUuid: string }>()

const TITRE = 'Paramètres du recrutement'
const ONGLETS = { etapes: 'Étapes de recrutement', equipe: 'Équipe de recrutement' } as const
const ICONES = { etapes: 'ri:route-line', equipe: 'ri:team-line' }

const { recrutementDetail, intitule } = useRecrutementDetail(() => props)
const recrutement = computed(() => ({
  name: CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban,
  params: { organismeUuid: props.organismeUuid, recrutementUuid: props.recrutementUuid },
}))
const breadcrumb = computed<CspBreadcrumbItem[]>(() => [
  homeBreadcrumbItem(props.organismeUuid),
  recrutementsBreadcrumbItem(props.organismeUuid, recrutementDetail.value?.archive),
  ...(intitule.value ? [{ label: intitule.value, to: recrutement.value }] : []),
  { label: TITRE },
])
const meta = computed<CspMetaItem[]>(() => (intitule.value ? [{ icon: 'ri:briefcase-line', label: intitule.value, srLabel: 'Recrutement' }] : []))

const onglets = tabItems(ONGLETS, ICONES)
const actif = useRouteTab<keyof typeof ONGLETS>(PARAMETRES_RECRUTEMENT_ROUTES, 'etapes')
useDocumentTitle(() => ONGLETS[actif.value], intitule)
</script>

<template>
  <CspPageHeader
    :title="TITRE"
    :breadcrumb="breadcrumb"
    :back-link="{ to: recrutement, label: 'Retour au recrutement' }"
  >
    <template #subtitle>
      <CspMetaList :items="meta" />
    </template>
  </CspPageHeader>
  <CspPageContainer
    v-model:active-tab="actif"
    :tabs="onglets"
  >
    <template #tab>
      <router-view :key="recrutementUuid" />
    </template>
  </CspPageContainer>
</template>
