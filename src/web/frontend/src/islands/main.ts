import type { App, Component } from 'vue'
import { createApp } from 'vue'
import EmployerCombobox from './EmployerCombobox.vue'
import StructureTree from './StructureTree.vue'

const ISLANDS: Record<string, Component> = {
  'employer-combobox': EmployerCombobox,
  'structure-tree': StructureTree,
}

const mounted = new Map<HTMLElement, App>()

function mountIslands(root: ParentNode): void {
  for (const [element, app] of mounted) {
    if (!element.isConnected) {
      app.unmount()
      mounted.delete(element)
    }
  }
  root.querySelectorAll<HTMLElement>('[data-island]').forEach((element) => {
    const { island, ...props } = element.dataset
    const component = island ? ISLANDS[island] : undefined
    if (!component || mounted.has(element)) {
      return
    }
    const app = createApp(component, props)
    app.mount(element)
    mounted.set(element, app)
  })
}

mountIslands(document)
document.addEventListener('htmx:load', (event) => {
  if (event.target instanceof Element) {
    mountIslands(event.target)
  }
})
