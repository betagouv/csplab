<script setup lang="ts">
import type { CreateOrganismePayload, SiretRejection, UpdateOrganismePayload } from '../types'
import { computed, ref } from 'vue'
import { errorText, hasErrorCode, HttpError } from '@/api/errors'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspSkeletonTable from '@/components/base/CspSkeleton/CspSkeletonTable.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { createRequest } from '@/composables/ui/useRequest'
import { useRequestOpen } from '@/composables/ui/useRequestOpen'
import { useToast } from '@/composables/ui/useToast'
import AgentSummaryList from '@/features/agents/components/AgentSummaryList.vue'
import { can } from '@/utils/authorizedActions'
import { pluralize } from '@/utils/format'
import { ORGANISMES_LIST_COLUMNS } from '../columns'
import { provideOrganismeEdition } from '../composables/useOrganismeEdition'
import { useOrganismes } from '../composables/useOrganismes'
import { ORGANISMES_PAGE_SIZE } from '../constants/organisme'
import AttachAgentDrawer from './AttachAgentDrawer.vue'
import OrganismeForm from './OrganismeForm.vue'

const { page, search, organismes, count, pending, error, create, creating, update, updating } = useOrganismes()
const edition = provideOrganismeEdition()

const showSkeleton = useMinimumPending(pending)

const creationOpen = ref(false)
const siretRejection = ref<SiretRejection | null>(null)
const superviseurAddition = createRequest<string>()
const superviseurDrawerOpen = useRequestOpen(superviseurAddition)

const drawerOpen = computed({
  get: () => creationOpen.value || edition.requested !== null,
  set: (value) => {
    if (!value) {
      creationOpen.value = false
      siretRejection.value = null
      edition.clear()
    }
  },
})

const saving = computed(() => creating.value || updating.value)

const countLabel = computed(() => (error.value ? '' : `${count.value} ${pluralize(count.value, 'organisme')}`))

const { addToast } = useToast()

async function handleCreate(payload: CreateOrganismePayload): Promise<void> {
  try {
    await create(payload)
    addToast({ variant: 'success', title: 'Organisme créé' })
    drawerOpen.value = false
  }
  catch (submitError) {
    const message = siretRejectionMessage(submitError)
    if (message) {
      siretRejection.value = { siret: payload.siret, message }
      return
    }
    addToast({ variant: 'error', title: 'La création de l\'organisme a échoué', description: errorText(submitError) })
  }
}

function siretRejectionMessage(submitError: unknown): string | undefined {
  if (hasErrorCode(submitError, 'siret_already_exists')) {
    return errorText(submitError)
  }
  return submitError instanceof HttpError ? submitError.fields.siret?.[0] : undefined
}

async function handleUpdate(payload: UpdateOrganismePayload): Promise<void> {
  if (!edition.requested) {
    return
  }
  try {
    await update({ organismeUuid: edition.requested.uuid, payload })
    addToast({ variant: 'success', title: 'Organisme modifié' })
    drawerOpen.value = false
  }
  catch (updateError) {
    addToast({ variant: 'error', title: 'La modification de l\'organisme a échoué', description: errorText(updateError) })
  }
}
</script>

<template>
  <section class="organismes-section">
    <CspTableToolbar
      :count="countLabel"
      :pending="showSkeleton"
      :bordered="false"
    >
      <CspSearchBar
        v-model="search"
        mode="live"
        label="Rechercher un organisme, un siret"
        hide-label
        placeholder="Rechercher un organisme, un siret"
      />
      <CspButton
        label="Ajouter un organisme"
        icon="ri:add-line"
        is-icon-left
        @click="creationOpen = true"
      />
    </CspTableToolbar>
    <CspAsyncSection
      :pending="showSkeleton"
      :error="error"
      loading-label="Chargement des organismes"
      error-title="Impossible de charger les organismes"
    >
      <template #skeleton>
        <CspSkeletonTable
          :columns="ORGANISMES_LIST_COLUMNS.length"
        />
      </template>

      <CspDataTable
        v-model:page="page"
        :rows="organismes"
        manual
        :row-count="count"
        :columns="ORGANISMES_LIST_COLUMNS"
        :row-key="row => row.uuid"
        caption="Organismes"
        empty-label="Aucun organisme"
        :page-size="ORGANISMES_PAGE_SIZE"
      >
        <template #cell-superviseurs="{ row }">
          <AgentSummaryList
            :agents="row.superviseurs"
            :subject="row.nom"
          >
            <template #empty>
              <CspButton
                v-if="can(row.authorized_actions, 'attach_organisme_agent')"
                label="Ajouter un superviseur"
                variant="secondary"
                size="sm"
                :aria-label="`Ajouter un superviseur à ${row.nom}`"
                @click="superviseurAddition.request(row.uuid)"
              />
              <span
                v-else
                class="organismes-section__aucun-superviseur"
              >Aucun superviseur</span>
            </template>
          </AgentSummaryList>
        </template>
      </CspDataTable>
    </CspAsyncSection>

    <CspDrawer
      v-model:open="drawerOpen"
      :title="edition.requested ? 'Modifier l\'organisme' : 'Ajouter un organisme'"
      size="md"
    >
      <OrganismeForm
        :organisme="edition.requested"
        :saving="saving"
        :siret-rejection="siretRejection"
        @create="handleCreate"
        @update="handleUpdate"
        @cancel="drawerOpen = false"
      />
    </CspDrawer>

    <AttachAgentDrawer
      v-model:open="superviseurDrawerOpen"
      :organisme-uuid="superviseurAddition.requested ?? ''"
      role="superviseur"
    />
  </section>
</template>

<style scoped lang="scss">
.organismes-section__aucun-superviseur {
  color: var(--text-mention-grey);
}
</style>
