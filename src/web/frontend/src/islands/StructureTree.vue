<script setup lang="ts">
import type { Employer } from './employer'
import { TreeItem, TreeRoot } from 'reka-ui'
import { computed, onMounted, ref } from 'vue'
import { bindEmployerField, chooseEmployer, employer, fetchJson } from './employer'

interface TreeNode {
  key: string
  name: string
  versant?: string
  employer?: Employer
  children?: TreeNode[]
}

interface TreeSelectEvent {
  preventDefault: () => void
  detail: { originalEvent: Event }
}

const props = defineProps<{
  fieldId: string
  treeUrl: string
  leavesUrl: string
}>()

bindEmployerField(props.fieldId)

const nodes = ref<TreeNode[]>([])
const expanded = ref<string[]>([])
const loaded = new Set<string>()

onMounted(async () => {
  const { versants } = await fetchJson<{ versants: { name: string, types: { name: string }[] }[] }>(props.treeUrl, {})
  nodes.value = versants.map(versant => ({
    key: versant.name,
    name: versant.name,
    children: versant.types.map(kind => ({
      key: `${versant.name}/${kind.name}`,
      name: kind.name,
      versant: versant.name,
      children: [],
    })),
  }))
})

const leaves = computed(() => nodes.value.flatMap(versant => versant.children ?? []).flatMap(kind => kind.children ?? []))

const selected = computed({
  get: () => leaves.value.find(leaf => leaf.employer?.id === employer.value?.id),
  set: (leaf: TreeNode | undefined) => chooseEmployer(leaf?.employer ?? null),
})

async function loadLeaves(kind: TreeNode): Promise<void> {
  if (!kind.versant || loaded.has(kind.key)) {
    return
  }
  loaded.add(kind.key)
  const { employers } = await fetchJson<{ employers: Employer[] }>(props.leavesUrl, { versant: kind.versant, type: kind.name })
  kind.children = employers.map(item => ({ key: `employer/${item.id}`, name: item.name, employer: item }))
}

function onExpandedChange(keys: string[]): void {
  expanded.value = keys
  nodes.value
    .flatMap(versant => versant.children ?? [])
    .filter(kind => keys.includes(kind.key))
    .forEach(kind => void loadLeaves(kind))
}

function onSelect(event: TreeSelectEvent, node: TreeNode): void {
  if (node.employer) {
    return
  }
  event.preventDefault()
  if (event.detail.originalEvent.type === 'keydown') {
    onExpandedChange(expanded.value.includes(node.key)
      ? expanded.value.filter(key => key !== node.key)
      : [...expanded.value, node.key])
  }
}
</script>

<template>
  <TreeRoot
    v-slot="{ flattenItems }"
    v-model="selected"
    class="csplab-tree"
    aria-label="Structures employeuses"
    :items="nodes"
    :get-key="(node: TreeNode) => node.key"
    :get-children="(node: TreeNode) => node.children"
    :expanded="expanded"
    @update:expanded="onExpandedChange"
  >
    <TreeItem
      v-for="item in flattenItems"
      :key="item._id"
      v-bind="item.bind"
      :class="{ 'csplab-tree__leaf': !item.hasChildren }"
      @select="onSelect($event, item.value)"
    >
      <span class="csplab-tree__label">
        <span
          v-if="item.hasChildren"
          class="csplab-tree__toggle fr-icon-arrow-right-s-line fr-icon--sm"
          aria-hidden="true"
        />{{ item.value.name }}
      </span>
    </TreeItem>
  </TreeRoot>
</template>
