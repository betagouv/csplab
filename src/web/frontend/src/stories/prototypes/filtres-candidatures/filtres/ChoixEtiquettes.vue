<script setup lang="ts">
import type { Etiquette } from './filtres'
import { computed, ref } from 'vue'
import CspCombobox from '@/components/base/CspCombobox/CspCombobox.vue'
import { useTextSearch } from '@/composables/data/useTextSearch'
// eslint-disable-next-line no-restricted-imports -- proto : étiquettes affichées comme dans l'application
import TagList from '@/features/tags/components/TagList.vue'

// Étiquettes en liste déroulante avec recherche : le panneau garde la même hauteur quel que soit leur nombre (Alice,
// 17/12/2026). Les étiquettes choisies s'ajoutent dessous, avec leur couleur. Deux composants existants, sans style ajouté.
const props = defineProps<{ etiquettes: Etiquette[] }>()
const choisies = defineModel<string[]>({ required: true })

const valeur = ref<string | null>(null)
const restantes = computed(() => props.etiquettes.filter(e => !choisies.value.includes(e.uuid)))
const { search, filtered } = useTextSearch(restantes, e => [e.name])
const options = computed(() => filtered.value.map(e => ({ value: e.uuid, label: e.name })))
const selection = computed(() => props.etiquettes.filter(e => choisies.value.includes(e.uuid)))

function choisir(uuid: string | null) {
  if (uuid && !choisies.value.includes(uuid)) {
    choisies.value = [...choisies.value, uuid]
  }
  valeur.value = null
  search.value = ''
}
</script>

<template>
  <div class="etiquettes">
    <CspCombobox
      v-model:search-term="search"
      :model-value="valeur"
      label="Étiquettes"
      placeholder="Rechercher une étiquette"
      :options="options"
      empty-label="Aucune étiquette ne correspond."
      @update:model-value="choisir"
    />
    <TagList
      v-if="selection.length"
      :tags="selection"
      :dismiss-label="e => `Retirer l'étiquette ${e.name}`"
      @dismiss="e => choisies = choisies.filter(u => u !== e.uuid)"
    />
  </div>
</template>

<style scoped lang="scss">
.etiquettes {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}
</style>
