import { defineCustomElement } from 'vue'
import CompareButton from './CompareButton.vue'
import ComparisonCount from './ComparisonCount.vue'
import ComparisonPanel from './ComparisonPanel.vue'
import EmployerCombobox from './EmployerCombobox.vue'
import OfferMatch from './OfferMatch.vue'
import { syncSortWithProfile } from './offerSelection'
import ProfilePanel from './ProfilePanel.vue'
import SelectionStatus from './SelectionStatus.vue'
import StructureTree from './StructureTree.vue'

const elements = {
  'csplab-employer-combobox': EmployerCombobox,
  'csplab-structure-tree': StructureTree,
  'csplab-profile-panel': ProfilePanel,
  'csplab-offer-match': OfferMatch,
  'csplab-compare-button': CompareButton,
  'csplab-comparison-count': ComparisonCount,
  'csplab-comparison-panel': ComparisonPanel,
  'csplab-selection-status': SelectionStatus,
}

for (const [name, component] of Object.entries(elements)) {
  customElements.define(name, defineCustomElement(component, { shadowRoot: false }))
}

syncSortWithProfile()
