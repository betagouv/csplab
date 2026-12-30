<script setup lang="ts">
import type { CspBreadcrumbItem } from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import { computed } from 'vue'
import { isHttpStatus } from '@/api/errors'
import CspPageContainer from '@/components/layout/CspPageContainer/CspPageContainer.vue'
import CspPageHeader from '@/components/layout/CspPageHeader/CspPageHeader.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { useDocumentTitle } from '@/composables/ui/useDocumentTitle'
import { useRecrutementDetail } from '@/features/recrutements/composables/useRecrutementDetail'
import { homeBreadcrumbItem, recrutementsBreadcrumbItem } from '@/router/breadcrumb'
import { CANDIDATURES_LAYOUT_ROUTE_NAMES } from '@/router/names'
import { can } from '@/utils/authorizedActions'
import ForbiddenView from '@/views/ForbiddenView.vue'
import NotFoundView from '@/views/NotFoundView.vue'
import EtapesRecrutementSection from '../components/EtapesRecrutementSection.vue'
import { ETAPES_TEXTS_OFFRE } from '../constants/etape-recrutement'

const props = defineProps<{
  organismeUuid: string
  recrutementUuid: string
}>()

const { recrutementDetail, intitule, pending, error } = useRecrutementDetail(() => props)
const showTitleSkeleton = useMinimumPending(pending)

const forbidden = computed(() =>
  Boolean(recrutementDetail.value) && !can(recrutementDetail.value?.authorized_actions, 'update_recrutement_etapes'),
)
const notFound = computed(() => isHttpStatus(error.value, 404))

const candidaturesRoute = computed(() => ({
  name: CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban,
  params: { organismeUuid: props.organismeUuid, recrutementUuid: props.recrutementUuid },
}))

const ETAPES_LABEL = 'Étapes de recrutement'

useDocumentTitle(ETAPES_LABEL, intitule)

const breadcrumb = computed<CspBreadcrumbItem[]>(() => [
  homeBreadcrumbItem(props.organismeUuid),
  recrutementsBreadcrumbItem(props.organismeUuid, recrutementDetail.value?.archive),
  ...(intitule.value ? [{ label: intitule.value, to: candidaturesRoute.value }] : []),
  { label: ETAPES_LABEL },
])
</script>

<template>
  <ForbiddenView v-if="forbidden" />
  <NotFoundView v-else-if="notFound" />
  <template v-else>
    <CspPageHeader
      :breadcrumb="breadcrumb"
      title="Personnaliser les étapes de ce recrutement"
      :back-link="{ to: candidaturesRoute, label: 'Retour au recrutement' }"
      :show-title-skeleton="showTitleSkeleton"
    />
    <span
      v-if="pending"
      class="sr-only"
      role="status"
    >
      Chargement du recrutement
    </span>
    <CspPageContainer
      v-else
      width="reading"
    >
      <EtapesRecrutementSection
        :params="{ type: 'offre', organismeUuid, recrutementUuid }"
        :texts="ETAPES_TEXTS_OFFRE"
      />
    </CspPageContainer>
  </template>
</template>
