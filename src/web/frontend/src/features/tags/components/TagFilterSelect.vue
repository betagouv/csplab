<script setup lang="ts">
import type { TagSummary } from '../types'
import { computed, nextTick, useId, useTemplateRef } from 'vue'
import CspCombobox from '@/components/base/CspCombobox/CspCombobox.vue'
import { useTextSearch } from '@/composables/data/useTextSearch'
import TagList from './TagList.vue'

const props = defineProps<{
  tags: TagSummary[]
}>()

const selectedUuids = defineModel<string[]>({ required: true })

const selectedTags = computed(() => props.tags.filter(({ uuid }) => selectedUuids.value.includes(uuid)))
const remainingTags = computed(() => props.tags.filter(({ uuid }) => !selectedUuids.value.includes(uuid)))

const { search, filtered } = useTextSearch(remainingTags, tag => [tag.name])
const options = computed(() => filtered.value.map(({ uuid, name }) => ({ value: uuid, label: name })))

function select(uuid: string | null): void {
  if (uuid) {
    selectedUuids.value = [...selectedUuids.value, uuid]
  }
  search.value = ''
}

const comboboxId = useId()

const root = useTemplateRef('root')

async function remove(tag: TagSummary): Promise<void> {
  const index = selectedTags.value.indexOf(tag)
  selectedUuids.value = selectedUuids.value.filter(uuid => uuid !== tag.uuid)
  await nextTick()
  const removeButtons = [...root.value?.querySelectorAll('button') ?? []]
  const next = removeButtons[index] ?? removeButtons.at(-1) ?? document.getElementById(comboboxId)
  next?.focus()
}
</script>

<template>
  <div
    ref="root"
    class="tag-filter-select"
  >
    <CspCombobox
      :id="comboboxId"
      v-model:search-term="search"
      :model-value="null"
      label="Étiquettes"
      placeholder="Rechercher une étiquette"
      :options="options"
      empty-label="Aucune étiquette ne correspond."
      @update:model-value="select"
    />
    <TagList
      v-if="selectedTags.length > 0"
      :tags="selectedTags"
      aria-label="Étiquettes choisies"
      :dismiss-label="tag => `Retirer l'étiquette ${tag.name}`"
      @dismiss="remove"
    />
  </div>
</template>

<style scoped lang="scss">
.tag-filter-select {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}
</style>
