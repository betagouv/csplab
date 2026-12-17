<script setup lang="ts">
import { computed, nextTick, useTemplateRef, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckboxGroup from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import ChampDate from '../variants/mvp/ChampDate.vue'
import ChoixEtiquettes from './ChoixEtiquettes.vue'
import { OPTIONS_DATE, useFiltres } from './filtres'

// Panneau « Filtres » complété (ticket betagouv/csplab#2824) : on fait défiler la liste des filtres ; « Appliquer » et
// « Réinitialiser » restent visibles en bas (le panneau de l'application les place à la fin de la liste).
const open = defineModel<boolean>('open', { required: true })
const { draft, canReset, etapes, etiquettes, apply, reset } = useFiltres()
const erreurPeriode = computed(() => draft.date === 'periode' && Boolean(draft.du && draft.au) && draft.du > draft.au)

// « Choisir une période » : les deux dates s'ajoutent en bas du panneau, on les amène à l'écran.
const blocDate = useTemplateRef('blocDate')
watch(() => draft.date, async (v) => {
  if (open.value && v === 'periode') {
    await nextTick()
    blocDate.value?.scrollIntoView({ block: 'end' })
  }
})

function appliquer() {
  if (erreurPeriode.value) {
    return
  }
  apply()
  open.value = false
}
</script>

<template>
  <CspDrawer
    v-model:open="open"
    title="Filtres"
  >
    <div class="filtres">
      <CspCheckboxGroup
        v-model="draft.etapes"
        label="Étapes de recrutement"
        :options="etapes"
      />
      <ChoixEtiquettes
        v-if="etiquettes.length"
        v-model="draft.etiquettes"
        :etiquettes="etiquettes"
      />
      <CspCheckboxGroup
        v-model="draft.conversations"
        label="Conversations"
        :options="[{ value: 'non_lues', label: 'Non lues' }]"
      />
      <div
        ref="blocDate"
        class="filtres__date"
      >
        <CspSelect
          v-model="draft.date"
          label="Date de candidature"
          :options="OPTIONS_DATE"
        />
        <template v-if="draft.date === 'periode'">
          <ChampDate
            v-model="draft.du"
            label="Du"
          />
          <ChampDate
            v-model="draft.au"
            label="Au"
            :error="erreurPeriode"
            :error-message="erreurPeriode ? 'La date de fin doit être après la date de début.' : undefined"
          />
        </template>
      </div>
    </div>
    <template #footer>
      <CspButton
        class="filtres__action"
        label="Réinitialiser"
        variant="tertiary"
        icon="ri:refresh-line"
        is-icon-left
        :disabled="!canReset"
        @click="reset"
      />
      <CspButton
        class="filtres__action"
        label="Appliquer les filtres"
        @click="appliquer"
      />
    </template>
  </CspDrawer>
</template>

<style scoped lang="scss">
.filtres {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.filtres__date {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.filtres__action {
  flex: 1;
}
</style>
