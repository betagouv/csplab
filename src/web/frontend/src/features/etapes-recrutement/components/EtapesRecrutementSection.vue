<script setup lang="ts">
import type { EtapesRecrutementType } from '../composables/useEtapesRecrutement'
import type { EtapesListeTexts } from '../constants/etape-recrutement'
import type { EtapeRecrutement } from '../types'
import { ref, watch } from 'vue'
import { ValidationError } from '@/api/errors'
import CspAsyncSection from '@/components/base/CspAsyncSection/CspAsyncSection.vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSkeletonSortableList from '@/components/base/CspSkeleton/CspSkeletonSortableList.vue'
import CspSortableList from '@/components/base/CspSortableList/CspSortableList.vue'
import { useMinimumPending } from '@/composables/async/useMinimumPending'
import { useToast } from '@/composables/ui/useToast'
import { can } from '@/utils/authorizedActions'
import { quote } from '@/utils/format'
import { useEtapesRecrutement } from '../composables/useEtapesRecrutement'
import { CATEGORIE_CONFIG } from '../constants/etape-recrutement'

const props = defineProps<{
  params: EtapesRecrutementType
  texts: EtapesListeTexts
}>()

const {
  etapes,
  loading,
  saving,
  error,
  canAddEtape,
  canEditEtapes,
  reorderEtapes,
  addEtape,
  addEtapeAt,
  renameEtape,
  removeEtape,
  resetEtapes,
} = useEtapesRecrutement(props.params)

const showSkeleton = useMinimumPending(loading)

const { addToast } = useToast()

function toastFailure(title: string, failure: unknown): void {
  const reason = failure instanceof ValidationError ? failure.fieldErrors.error?.[0] : undefined
  addToast({ variant: 'error', title, description: reason })
}

async function handleReorder(nouvellesEtapes: EtapeRecrutement[]): Promise<void> {
  try {
    await reorderEtapes(nouvellesEtapes)
  }
  catch (reorderError) {
    toastFailure('Le déplacement de l\'étape a échoué', reorderError)
  }
}

type ModalMode = 'add' | 'add-at' | 'rename'

const modalOpen = ref(false)
const modalMode = ref<ModalMode>('add')
const modalNom = ref('')
const modalEtapeUuid = ref<string | null>(null)
const modalInsertIndex = ref<number | null>(null)
const modalNameError = ref('')

watch(modalNom, () => {
  modalNameError.value = ''
})

const NAME_TAKEN_MESSAGE = 'Une étape portant ce nom existe déjà dans le processus.'
const UNIQUE_NAME_RULE = 'Chaque couple (nom, catégorie) doit être unique'

function isNameTaken(nom: string): boolean {
  const namesakes = etapes.value.filter(etape => etape.nom === nom)
  return namesakes.length > 0 && !namesakes.some(etape => etape.uuid === modalEtapeUuid.value)
}

function isNameTakenRejection(failure: unknown): boolean {
  return failure instanceof ValidationError && Boolean(failure.fieldErrors.error?.[0]?.includes(UNIQUE_NAME_RULE))
}

const modalTitle: Record<ModalMode, string> = {
  'add': 'Ajouter une étape',
  'add-at': 'Ajouter une étape',
  'rename': 'Renommer l\'étape',
}

const modalConfirmLabel: Record<ModalMode, string> = {
  'add': 'Ajouter',
  'add-at': 'Ajouter',
  'rename': 'Renommer',
}

const modalFailureTitle: Record<ModalMode, string> = {
  'add': 'L\'ajout de l\'étape a échoué',
  'add-at': 'L\'ajout de l\'étape a échoué',
  'rename': 'Le renommage de l\'étape a échoué',
}

const deleteModalOpen = ref(false)
const deleteEtapeUuid = ref<string | null>(null)
const deleteEtapeNom = ref('')

function openDeleteModal(etape: EtapeRecrutement) {
  deleteEtapeUuid.value = etape.uuid
  deleteEtapeNom.value = etape.nom
  deleteModalOpen.value = true
}

async function handleDeleteConfirm() {
  if (!deleteEtapeUuid.value) {
    return
  }

  try {
    await removeEtape(deleteEtapeUuid.value)
    deleteModalOpen.value = false
  }
  catch (deletionError) {
    toastFailure('La suppression de l\'étape a échoué', deletionError)
  }
}

const resetModalOpen = ref(false)

async function handleResetConfirm() {
  try {
    await resetEtapes()
    resetModalOpen.value = false
  }
  catch (resetError) {
    toastFailure('La réinitialisation des étapes a échoué', resetError)
  }
}

function openAddModal() {
  modalMode.value = 'add'
  modalNom.value = ''
  modalNameError.value = ''
  modalEtapeUuid.value = null
  modalInsertIndex.value = null
  modalOpen.value = true
}

function openAddAtModal(index: number) {
  modalMode.value = 'add-at'
  modalNom.value = ''
  modalNameError.value = ''
  modalEtapeUuid.value = null
  modalInsertIndex.value = index
  modalOpen.value = true
}

function openRenameModal(etape: EtapeRecrutement) {
  modalMode.value = 'rename'
  modalNom.value = etape.nom
  modalNameError.value = ''
  modalEtapeUuid.value = etape.uuid
  modalInsertIndex.value = null
  modalOpen.value = true
}

async function handleModalConfirm() {
  const nom = modalNom.value.trim()
  if (!nom) {
    return
  }
  if (isNameTaken(nom)) {
    modalNameError.value = NAME_TAKEN_MESSAGE
    return
  }

  try {
    if (modalMode.value === 'add') {
      await addEtape(nom)
    }
    else if (modalMode.value === 'add-at' && modalInsertIndex.value !== null) {
      await addEtapeAt(nom, modalInsertIndex.value)
    }
    else if (modalMode.value === 'rename' && modalEtapeUuid.value) {
      await renameEtape(modalEtapeUuid.value, nom)
    }
    modalOpen.value = false
  }
  catch (saveError) {
    if (isNameTakenRejection(saveError)) {
      modalNameError.value = NAME_TAKEN_MESSAGE
    }
    else {
      toastFailure(modalFailureTitle[modalMode.value], saveError)
    }
  }
}

function isEtapeMovable(etape: EtapeRecrutement): boolean {
  return can(etape.etape_actions, 'move_etape')
}

function getMenuSections(
  item: EtapeRecrutement,
  index: number,
  canMoveUp: boolean,
  canMoveDown: boolean,
  moveUp: () => void,
  moveDown: () => void,
) {
  const actions = item.etape_actions
  return [
    {
      items: can(actions, 'rename_etape')
        ? [{ label: 'Renommer', icon: 'ri:edit-line', onSelect: () => openRenameModal(item) }]
        : [],
    },
    {
      items: [
        ...(can(actions, 'insert_etape_before')
          ? [{ label: 'Ajouter une étape au-dessus', icon: 'ri:add-line', onSelect: () => openAddAtModal(index) }]
          : []),
        ...(can(actions, 'insert_etape_after')
          ? [{ label: 'Ajouter une étape en dessous', icon: 'ri:add-line', onSelect: () => openAddAtModal(index + 1) }]
          : []),
      ],
    },
    {
      items: isEtapeMovable(item)
        ? [
            { label: 'Monter', icon: 'ri:arrow-up-s-line', disabled: !canMoveUp, onSelect: moveUp },
            { label: 'Descendre', icon: 'ri:arrow-down-s-line', disabled: !canMoveDown, onSelect: moveDown },
          ]
        : [],
    },
    {
      items: can(actions, 'delete_etape')
        ? [{ label: 'Supprimer', icon: 'ri:delete-bin-line', destructive: true, onSelect: () => openDeleteModal(item) }]
        : [],
    },
  ].filter(section => section.items.length > 0)
}
</script>

<template>
  <div class="etapes-list">
    <div class="etapes-list__main">
      <header class="etapes-list__header">
        <h2 class="etapes-list__title">
          {{ texts.title }}
        </h2>
        <div class="etapes-list__actions">
          <CspButton
            v-if="canEditEtapes"
            label="Réinitialiser"
            icon="ri:restart-line"
            variant="tertiary"
            is-icon-left
            :disabled="saving"
            @click="resetModalOpen = true"
          />
          <CspButton
            v-if="canAddEtape"
            label="Ajouter une étape"
            icon="ri:add-line"
            variant="secondary"
            is-icon-left
            :disabled="saving"
            @click="openAddModal"
          />
        </div>
      </header>

      <CspAsyncSection
        :pending="showSkeleton"
        :error="error"
        loading-label="Chargement des étapes"
        error-title="Une erreur est survenue lors du chargement des étapes."
      >
        <template #skeleton>
          <CspSkeletonSortableList :rows="6" />
        </template>
        <CspSortableList
          :items="[...etapes]"
          :get-item-key="(etape) => etape.uuid"
          :get-item-label="(etape) => etape.nom"
          :is-item-draggable="isEtapeMovable"
          :get-item-variant="(etape) => isEtapeMovable(etape) ? 'default' : 'alt'"
          show-position
          handle-placement="gutter"
          @reorder="handleReorder"
        >
          <template #header>
            <span class="etapes-list__header-ordre">Ordre</span>
            <span class="etapes-list__header-nom">Nom de l'étape</span>
            <span class="etapes-list__header-statut">Statut visible par le candidat</span>
            <span class="etapes-list__header-actions" />
          </template>
          <template #item="{ item, index, canMoveUp, canMoveDown, moveUp, moveDown }">
            <span class="etapes-list__item-nom">{{ item.nom }}</span>
            <CspBadge
              class="etapes-list__item-badge"
              size="md"
              :icon="CATEGORIE_CONFIG[item.categorie].icon"
              :type="CATEGORIE_CONFIG[item.categorie].type"
              :label="CATEGORIE_CONFIG[item.categorie].label"
            />
            <CspDropdownMenu
              v-if="item.etape_actions.length > 0"
              :sections="getMenuSections(item, index, canMoveUp, canMoveDown, moveUp, moveDown)"
              side="bottom"
              align="end"
            >
              <template #trigger>
                <CspButton
                  icon="ri:more-2-fill"
                  variant="tertiary-no-outline"
                  size="sm"
                  :aria-label="`Actions pour ${item.nom}`"
                />
              </template>
            </CspDropdownMenu>
          </template>
        </CspSortableList>
      </CspAsyncSection>
    </div>

    <div class="etapes-list__aside">
      <CspCallout
        variant="info"
        :title="texts.calloutTitle"
        title-as="h3"
        :description="texts.calloutDescription"
      />
    </div>

    <CspDialog
      v-model:open="modalOpen"
      :title="modalTitle[modalMode]"
      size="sm"
    >
      <CspInput
        v-model="modalNom"
        label="Nom de l'étape"
        placeholder="Ex: Entretien technique"
        :error="Boolean(modalNameError)"
        :error-message="modalNameError"
        @keydown.enter="handleModalConfirm"
      />
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="modalOpen = false"
        />
        <CspButton
          :label="modalConfirmLabel[modalMode]"
          variant="primary"
          :disabled="!modalNom.trim() || saving"
          @click="handleModalConfirm"
        />
      </template>
    </CspDialog>

    <CspDialog
      v-model:open="deleteModalOpen"
      title="Supprimer l'étape"
      size="sm"
    >
      <template #description>
        Voulez-vous vraiment supprimer l'étape {{ quote(deleteEtapeNom) }}&nbsp;? Cette action est irréversible.
      </template>

      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="deleteModalOpen = false"
        />
        <CspButton
          label="Supprimer"
          variant="primary"
          :disabled="saving"
          @click="handleDeleteConfirm"
        />
      </template>
    </CspDialog>

    <CspDialog
      v-model:open="resetModalOpen"
      title="Réinitialiser les étapes"
      size="sm"
    >
      <template #description>
        {{ texts.resetDescription }}
      </template>

      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="resetModalOpen = false"
        />
        <CspButton
          label="Réinitialiser"
          variant="primary"
          :disabled="saving"
          @click="handleResetConfirm"
        />
      </template>
    </CspDialog>
  </div>
</template>

<style scoped lang="scss">
.etapes-list {
  display: flex;
  gap: var(--csp-space-16);
  max-width: var(--csp-page-container-reading-width);
}

.etapes-list__main {
  flex: 1;
  min-width: 0;
}

.etapes-list__aside {
  flex-shrink: 0;
  width: 20rem;
}

@container page (max-width: 64rem) {
  .etapes-list {
    flex-direction: column;
  }

  .etapes-list__aside {
    width: auto;
  }
}

.etapes-list__header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-3);
  min-height: 2.5rem;
  margin-bottom: var(--csp-space-6);
}

.etapes-list__title {
  margin: 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.etapes-list__actions {
  display: flex;
  gap: var(--csp-space-3);
}

.etapes-list__item-nom {
  flex: 1;
}

.etapes-list__item-badge {
  align-self: center;
}

.etapes-list__header-ordre {
  width: 3rem;
  text-align: center;
  flex-shrink: 0;
}

.etapes-list__header-nom {
  flex: 1;
}

.etapes-list__header-statut {
  flex-shrink: 0;
}

.etapes-list__header-actions {
  width: 2rem;
  flex-shrink: 0;
}
</style>
