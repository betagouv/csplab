<script setup lang="ts">
import type { EtapeRecrutement, KanbanColumn } from '../types'
import { computed, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import CspSelectionSummary from '@/components/base/CspSelectionSummary/CspSelectionSummary.vue'
import CspSeparator from '@/components/base/CspSeparator/CspSeparator.vue'
import { pluralize } from '@/utils/format'
import { etapeOptions } from '../format'

const props = defineProps<{
  open: boolean
  sourceEtape: KanbanColumn | null
  selectedCount: number
  etapes: EtapeRecrutement[]
}>()

const emit = defineEmits<{
  'update:open': [value: boolean]
  'confirm': [targetEtapeUuid: string]
}>()

const selectedEtapeUuid = ref<string>('')

watch(() => props.open, (isOpen) => {
  if (isOpen) {
    selectedEtapeUuid.value = ''
  }
})

const candidaturesLabel = computed(() =>
  `${props.selectedCount} ${pluralize(props.selectedCount, 'candidature')}`)

const summary = computed(() => `${candidaturesLabel.value} de la colonne ${props.sourceEtape?.nom}`)

const options = computed(() => etapeOptions(props.etapes, props.sourceEtape?.uuid ?? ''))

const canConfirm = computed(() => {
  return props.selectedCount > 0 && selectedEtapeUuid.value !== '' && props.sourceEtape && selectedEtapeUuid.value !== props.sourceEtape.uuid
})

function handleConfirm(): void {
  if (canConfirm.value) {
    emit('confirm', selectedEtapeUuid.value)
  }
}
</script>

<template>
  <CspDrawer
    :open="open"
    size="md"
    :show-close="false"
    @update:open="emit('update:open', $event)"
  >
    <template #start>
      <CspButton
        variant="tertiary-no-outline"
        size="sm"
        icon="ri:arrow-left-line"
        aria-label="Fermer"
        @click="emit('update:open', false)"
      />
    </template>

    <template #title>
      Changer d'étape
    </template>

    <div
      v-if="sourceEtape"
      class="changer-etape-drawer__content"
    >
      <CspSelectionSummary
        :summary="summary"
        @edit="emit('update:open', false)"
      />

      <CspSeparator />

      <CspRadioGroup
        v-model="selectedEtapeUuid"
        label="Sélectionner l'étape où déplacer les candidatures"
        :options="options"
      />
    </div>

    <template #footer>
      <div class="changer-etape-drawer__footer">
        <CspButton
          :label="`Déplacer ${candidaturesLabel}`"
          icon="ri:arrow-left-right-line"
          :disabled="!canConfirm"
          @click="handleConfirm"
        />
      </div>
    </template>
  </CspDrawer>
</template>

<style scoped lang="scss">
.changer-etape-drawer__content {
  display: flex;
  flex-direction: column;
  gap: var(--csp-drawer-body-gap);
}

.changer-etape-drawer__footer {
  width: 100%;

  :deep(.csp-btn) {
    width: 100%;
  }
}
</style>
