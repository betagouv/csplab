<script setup lang="ts">
import type { Membre } from './equipe'
import { computed, ref, useId } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawerFooter from '@/components/base/CspDrawer/CspDrawerFooter.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
// eslint-disable-next-line no-restricted-imports -- proto : mêmes champs que « Ajouter un membre »
import AgentEmail from '@/features/agents/components/AgentEmail.vue'
// eslint-disable-next-line no-restricted-imports -- proto : mêmes champs que « Ajouter un membre »
import { RECRUTEMENT_ROLE_OPTIONS } from '@/features/equipe-recrutement/constants/equipe-recrutement'
// eslint-disable-next-line no-restricted-imports -- proto : mêmes champs que « Ajouter un membre »
import TagSelect from '@/features/tags/components/TagSelect.vue'

// Les champs du panneau « Ajouter un membre » (rôle, étiquette), remplis avec les valeurs de la personne.
const props = defineProps<{ membre: Membre, organismeUuid: string, enCours?: boolean }>()
const emit = defineEmits<{
  enregistrer: [role: Membre['recrutement_role'], etiquette: string | null]
  annuler: []
}>()

const formId = useId()
const etiquetteDepart = props.membre.tags[0]?.uuid ?? null
const role = ref(props.membre.recrutement_role)
const etiquette = ref<string | null>(etiquetteDepart)
const inchange = computed(() => role.value === props.membre.recrutement_role && etiquette.value === etiquetteDepart)
</script>

<template>
  <form
    :id="formId"
    class="modifier"
    novalidate
    @submit.prevent="emit('enregistrer', role, etiquette)"
  >
    <AgentEmail :email="membre.email" />
    <CspRadioGroup
      v-model="role"
      label="Rôle dans le recrutement"
      name="role"
      :options="RECRUTEMENT_ROLE_OPTIONS"
    />
    <TagSelect
      v-model="etiquette"
      :organisme-uuid="organismeUuid"
      category="recrutement_agent"
    />
  </form>

  <CspDrawerFooter>
    <CspButton
      variant="secondary"
      type="button"
      label="Annuler"
      @click="emit('annuler')"
    />
    <CspButton
      type="submit"
      :form="formId"
      label="Enregistrer les modifications"
      icon="ri:save-3-line"
      is-icon-left
      :disabled="inchange || enCours"
    />
  </CspDrawerFooter>
</template>

<style scoped lang="scss">
.modifier {
  display: flex;
  flex-direction: column;
  gap: var(--csp-drawer-body-gap);
}
</style>
