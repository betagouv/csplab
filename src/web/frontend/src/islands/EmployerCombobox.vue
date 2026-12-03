<script setup lang="ts">
import type { Employer } from './employer'
import { ComboboxContent, ComboboxInput, ComboboxItem, ComboboxRoot } from 'reka-ui'
import { computed, ref, watch } from 'vue'
import { bindEmployerField, chooseEmployer, employer, fetchJson } from './employer'

const props = defineProps<{
  inputId: string
  fieldId: string
  suggestionsUrl: string
}>()

const SUGGESTIONS_DELAY_MS = 200

bindEmployerField(props.fieldId)

const searchTerm = ref(employer.value?.name ?? '')
const suggestions = ref<Employer[]>([])
const requested = ref(false)
const highlighted = ref<number | null>(null)

const open = computed({
  get: () => requested.value && suggestions.value.length > 0,
  set: (value: boolean) => {
    requested.value = value
  },
})

const selected = computed({
  get: () => employer.value?.id ?? null,
  set: (id: number | null) => {
    const next = suggestions.value.find(item => item.id === id) ?? null
    searchTerm.value = next?.name ?? ''
    requested.value = false
    chooseEmployer(next)
  },
})

watch(employer, (next) => {
  searchTerm.value = next?.name ?? ''
})

let timer: ReturnType<typeof setTimeout> | undefined
let pending: AbortController | undefined

async function loadSuggestions(text: string): Promise<void> {
  pending?.abort()
  pending = new AbortController()
  try {
    const { employers } = await fetchJson<{ employers: Employer[] }>(props.suggestionsUrl, { q: text }, pending.signal)
    suggestions.value = employers
    requested.value = true
  }
  catch (error) {
    if (!(error instanceof DOMException && error.name === 'AbortError')) {
      throw error
    }
  }
}

function onInput(event: Event): void {
  const text = (event.target as HTMLInputElement).value
  if (employer.value) {
    chooseEmployer(null)
  }
  clearTimeout(timer)
  if (!text.trim()) {
    suggestions.value = []
    return
  }
  timer = setTimeout(loadSuggestions, SUGGESTIONS_DELAY_MS, text)
}

function onHighlight(payload: { value: unknown } | undefined): void {
  highlighted.value = typeof payload?.value === 'number' ? payload.value : null
}
</script>

<template>
  <ComboboxRoot
    v-model="selected"
    v-model:open="open"
    as-child
    ignore-filter
    :reset-search-term-on-blur="false"
    :reset-search-term-on-select="false"
    @highlight="onHighlight"
  >
    <div class="fr-input-group csplab-combobox">
      <label
        class="fr-label"
        :for="inputId"
      >Rechercher un employeur</label>
      <ComboboxInput
        :id="inputId"
        v-model="searchTerm"
        class="fr-input"
        autocomplete="off"
        @input="onInput"
        @change.stop
      />
      <ComboboxContent
        position="inline"
        class="csplab-combobox__listbox"
        aria-label="Employeurs suggérés"
      >
        <ComboboxItem
          v-for="item in suggestions"
          :key="item.id"
          :value="item.id"
          as-child
        >
          <div
            class="csplab-combobox__option"
            :aria-selected="highlighted === item.id"
          >
            {{ item.name }}
          </div>
        </ComboboxItem>
      </ComboboxContent>
    </div>
  </ComboboxRoot>
</template>
