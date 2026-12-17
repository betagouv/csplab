<script setup lang="ts">
import type { CreateOrganismePayload, OrganismesList, SiretRejection, UpdateOrganismePayload, Versant } from '../types'
import type { CspRadioGroupOption } from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import { computed, ref, useId } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawerFooter from '@/components/base/CspDrawer/CspDrawerFooter.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import { labelOptions } from '@/utils/options'
import { SIRET_LENGTH, VERSANT_LABELS } from '../constants/organisme'
import { isSiretValid } from '../siret'

const props = defineProps<{
  organisme?: OrganismesList | null
  saving?: boolean
  siretRejection?: SiretRejection | null
}>()

const emit = defineEmits<{
  create: [payload: CreateOrganismePayload]
  update: [payload: UpdateOrganismePayload]
  cancel: []
}>()

const isEdition = computed(() => Boolean(props.organisme))

const nom = ref(props.organisme?.nom ?? '')
const siret = ref(props.organisme?.siret ?? '')
const versant = ref<Versant | ''>(props.organisme?.versant ?? '')
const gestionAts = ref<'oui' | 'non'>((props.organisme?.gestion_ats ?? true) ? 'oui' : 'non')
const siretValidationError = ref<string | null>(null)

const siretError = computed(() => {
  if (siretValidationError.value) {
    return siretValidationError.value
  }
  if (props.siretRejection && props.siretRejection.siret === siret.value) {
    return props.siretRejection.message
  }
  return null
})

function handleSiretInput(value: string): void {
  siretValidationError.value = null
  siret.value = value.replace(/\D/g, '')
}

const VERSANT_OPTIONS = labelOptions(VERSANT_LABELS)

const GESTION_OPTIONS: CspRadioGroupOption<'oui' | 'non'>[] = [
  { value: 'oui', label: 'Oui' },
  { value: 'non', label: 'Non' },
]

const canSubmit = computed(() =>
  nom.value.trim().length > 0
  && (isEdition.value || siret.value.length > 0)
  && versant.value !== '',
)

function handleSubmit(): void {
  if (!canSubmit.value || props.saving || versant.value === '') {
    return
  }
  const commonFields = {
    nom: nom.value.trim(),
    versant: versant.value,
    gestion_ats: gestionAts.value === 'oui',
  }
  if (isEdition.value) {
    emit('update', commonFields)
    return
  }
  if (siret.value.length !== SIRET_LENGTH) {
    siretValidationError.value = `Le SIRET doit comporter ${SIRET_LENGTH} chiffres.`
    return
  }
  if (!isSiretValid(siret.value)) {
    siretValidationError.value = 'Ce SIRET n\'est pas valide, vérifiez votre saisie.'
    return
  }
  emit('create', { ...commonFields, siret: siret.value })
}

const formId = useId()
</script>

<template>
  <form
    :id="formId"
    class="organisme-form"
    @submit.prevent="handleSubmit"
  >
    <p class="organisme-form__section-title">
      Détail de l'organisme
      <span class="organisme-form__required-hint">Champs obligatoires</span>
    </p>

    <CspInput
      v-model="nom"
      label="Nom de l'organisme"
      name="nom"
    />

    <CspInput
      :model-value="siret"
      label="SIRET de l'organisme"
      name="siret"
      :disabled="isEdition"
      :error="Boolean(siretError)"
      :error-message="siretError ?? undefined"
      @update:model-value="handleSiretInput"
    />

    <CspRadioGroup
      v-model="versant"
      label="Versant"
      name="versant"
      :options="VERSANT_OPTIONS"
    />

    <div>
      <CspRadioGroup
        v-model="gestionAts"
        label="Gestion des candidatures sur l'outil"
        name="gestion_ats"
        :options="GESTION_OPTIONS"
      />
      <p class="organisme-form__hint">
        L'organisme reçoit ses candidatures et traite ses recrutements sur l'outil
      </p>
    </div>
  </form>

  <CspDrawerFooter>
    <CspButton
      variant="secondary"
      type="button"
      label="Annuler"
      @click="emit('cancel')"
    />
    <CspButton
      type="submit"
      :form="formId"
      :label="isEdition ? 'Enregistrer les modifications' : 'Créer l\'organisme'"
      :icon="isEdition ? undefined : 'ri:add-line'"
      is-icon-left
      :disabled="!canSubmit || saving"
    />
  </CspDrawerFooter>
</template>

<style scoped lang="scss">
.organisme-form {
  display: flex;
  flex-direction: column;
  gap: var(--csp-drawer-body-gap);
}

.organisme-form__section-title {
  margin: 0;
  font-weight: var(--csp-font-weight-bold);
  display: flex;
  align-items: baseline;
  gap: var(--csp-space-3);
}

.organisme-form__required-hint {
  font-size: 0.75rem;
  font-weight: var(--csp-font-weight-regular);
  color: var(--text-mention-grey);
}

.organisme-form__hint {
  margin: var(--csp-space-1) 0 0;
  font-size: 0.75rem;
  color: var(--text-mention-grey);
}
</style>
