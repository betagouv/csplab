<script setup lang="ts">
import type { Role } from '../types'
import { computed, ref } from 'vue'
import { errorText } from '@/api/errors'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import { TABLE_PAGE_SIZE } from '@/components/base/CspDataTable/table'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspSkeletonTable from '@/components/base/CspSkeleton/CspSkeletonTable.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { useTextSearch } from '@/composables/data/useTextSearch'
import { useRequestOpen } from '@/composables/ui/useRequestOpen'
import { useToast } from '@/composables/ui/useToast'
import AgentRoleForm from '@/features/agents/components/AgentRoleForm.vue'
import { ORGANISME_ROLE_LABELS } from '@/features/agents/constants/agent'
import { agentSearchKeys, formatAgentLabel } from '@/features/agents/format'
import { pluralize } from '@/utils/format'
import { ORGANISME_AGENTS_COLUMNS } from '../columns'
import AttachAgentDrawer from '../components/AttachAgentDrawer.vue'
import { provideAgentActions } from '../composables/useAgentActions'
import { useOrganismeAgents } from '../composables/useOrganismeAgents'
import { useSoleResponsableRecrutements } from '../composables/useSoleResponsableRecrutements'
import { ROLE_FIELD_LABEL, ROLE_OPTIONS } from '../constants/organisme'
import { formatSoleResponsableWarning } from '../format'

const props = defineProps<{
  organismeUuid: string
}>()

const { agents, pending, error, revoke, revoking, changeRole, changingRole } = useOrganismeAgents(props.organismeUuid)
const { roleChange, revocation } = provideAgentActions()
const { addToast } = useToast()

const showSkeleton = useMinimumPending(pending)

const page = ref(1)
const revocationDialogOpen = useRequestOpen(revocation)
const attachDrawerOpen = ref(false)
const roleDrawerOpen = useRequestOpen(roleChange)

const soleResponsable = useSoleResponsableRecrutements(props.organismeUuid, () => revocation.requested)
const soleResponsableWarning = computed(() => {
  const agent = revocation.requested
  if (!agent) {
    return null
  }
  const agentLabel = formatAgentLabel(agent)
  if (soleResponsable.error.value) {
    return `Impossible de vérifier si ${agentLabel} est le seul responsable de recrutements en cours.`
  }
  return formatSoleResponsableWarning(agentLabel, soleResponsable.recrutements.value)
})

const rows = computed(() => agents.value ?? [])

const { search, filtered } = useTextSearch(rows, agentSearchKeys)

const countLabel = computed(() => {
  const count = filtered.value.length
  return `${count} ${pluralize(count, 'compte utilisateur', 'comptes utilisateurs')}`
})

async function handleRoleChange(role: Role): Promise<void> {
  const agent = roleChange.requested
  if (!agent) {
    return
  }
  try {
    await changeRole({ agent, role })
    addToast({
      variant: 'success',
      title: 'Rôle modifié',
      description: `${formatAgentLabel(agent)} est maintenant ${ORGANISME_ROLE_LABELS[role].toLowerCase()}.`,
    })
    roleDrawerOpen.value = false
  }
  catch (roleChangeError) {
    addToast({ variant: 'error', title: 'La modification du rôle a échoué', description: errorText(roleChangeError) })
  }
}

async function handleRevocation(): Promise<void> {
  if (!revocation.requested) {
    return
  }
  const agent = revocation.requested
  try {
    await revoke(agent)
    addToast({
      variant: 'success',
      title: 'Utilisateur révoqué',
      description: `${formatAgentLabel(agent)} n'a plus accès à l'organisme.`,
    })
    revocationDialogOpen.value = false
  }
  catch (revocationError) {
    addToast({ variant: 'error', title: 'La révocation a échoué', description: errorText(revocationError) })
  }
}
</script>

<template>
  <section class="organisme-agents-section">
    <div class="organisme-agents-section__intro">
      <h2 class="organisme-agents-section__title">
        Comptes utilisateurs de l'organisme
      </h2>
      <p class="organisme-agents-section__description">
        Participent aux recrutements auxquels ils sont rattachés,
        selon les droits qui leur sont attribués.
      </p>
    </div>

    <CspAsyncSection
      :pending="showSkeleton"
      :error="error"
      loading-label="Chargement des comptes utilisateurs"
      error-title="Impossible de charger les comptes utilisateurs"
    >
      <template #skeleton>
        <CspSkeletonTable
          :columns="ORGANISME_AGENTS_COLUMNS.length"
        />
      </template>

      <CspTableToolbar :count="countLabel">
        <CspSearchBar
          v-model="search"
          mode="live"
          label="Rechercher une personne"
          hide-label
          placeholder="Rechercher une personne"
        />
        <CspButton
          label="Ajouter un utilisateur"
          icon="ri:user-add-line"
          is-icon-left
          @click="attachDrawerOpen = true"
        />
      </CspTableToolbar>
      <CspDataTable
        v-model:page="page"
        :rows="filtered"
        :columns="ORGANISME_AGENTS_COLUMNS"
        :row-key="row => row.uuid"
        caption="Comptes utilisateurs de l'organisme"
        :page-size="TABLE_PAGE_SIZE"
      >
        <template #empty>
          <div class="organisme-agents-section__empty">
            <template v-if="search">
              <p class="organisme-agents-section__empty-title">
                Aucun utilisateur ne correspond à votre recherche.
              </p>
            </template>
            <template v-else>
              <p class="organisme-agents-section__empty-title">
                Aucun utilisateur rattaché à l'organisme.
              </p>
            </template>
          </div>
        </template>
      </CspDataTable>
    </CspAsyncSection>

    <AttachAgentDrawer
      v-model:open="attachDrawerOpen"
      :organisme-uuid="organismeUuid"
    />

    <CspDrawer
      v-model:open="roleDrawerOpen"
      title="Modifier les droits d'accès"
      size="md"
    >
      <AgentRoleForm
        v-if="roleChange.requested"
        :key="roleChange.requested.uuid"
        :email="roleChange.requested.email"
        :role="roleChange.requested.role"
        :role-label="ROLE_FIELD_LABEL"
        :options="ROLE_OPTIONS"
        :submitting="changingRole"
        @submit="handleRoleChange"
        @cancel="roleDrawerOpen = false"
      />
    </CspDrawer>

    <CspDialog
      v-model:open="revocationDialogOpen"
      title="Révoquer les accès"
      size="sm"
    >
      <template
        v-if="revocation.requested"
        #description
      >
        {{ formatAgentLabel(revocation.requested) }} sera retiré de cet organisme et perdra
        immédiatement l'accès à ses recrutements. Son compte restera actif et pourra
        être rattaché à nouveau ultérieurement.
      </template>

      <CspCallout
        v-if="soleResponsableWarning"
        variant="warning"
        :description="soleResponsableWarning"
      />

      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="revocationDialogOpen = false"
        />
        <CspButton
          label="Révoquer les accès"
          :disabled="revoking || soleResponsable.checking.value"
          @click="handleRevocation"
        />
      </template>
    </CspDialog>
  </section>
</template>

<style scoped lang="scss">
.organisme-agents-section__intro {
  margin-bottom: var(--csp-space-5);
}

.organisme-agents-section__title {
  font-weight: var(--csp-font-weight-bold);
  margin: 0 0 var(--csp-space-2);
  font-size: 1.125rem;
}

.organisme-agents-section__description {
  margin: 0;
  color: var(--text-mention-grey);
  font-size: 0.875rem;
  max-width: 65ch;
}

.organisme-agents-section__empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--csp-space-4);
  padding: var(--csp-space-6) 0;
}

.organisme-agents-section__empty-title {
  margin: 0;
}
</style>
