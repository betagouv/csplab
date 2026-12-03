import { defineCustomElement } from 'vue'
import EmployerCombobox from './EmployerCombobox.vue'
import StructureTree from './StructureTree.vue'

customElements.define('csplab-employer-combobox', defineCustomElement(EmployerCombobox, { shadowRoot: false }))
customElements.define('csplab-structure-tree', defineCustomElement(StructureTree, { shadowRoot: false }))
