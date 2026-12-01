// Cellules reprises du vrai tableau (`features/organismes/components/cells`), sans routeur ni droits : le nom de
// l'organisme en gras et le menu « … » d'actions. Le proto ne peut pas importer les composants des features.

import type { Organisme } from '../data/organismes'
import { defineComponent, h } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'

export const OrganismeNomCell = defineComponent({
  inheritAttrs: false,
  props: { row: { type: Object as () => Organisme, required: true } },
  setup: props => () => h('span', { class: 'organisme-nom-cell' }, props.row.nom),
})

export const OrganismeActionsCell = defineComponent({
  inheritAttrs: false,
  props: { row: { type: Object as () => Organisme, required: true } },
  setup: props => () => h('div', { style: 'display: flex; justify-content: flex-end' }, h(CspDropdownMenu, {
    sections: [{ items: [
      { label: 'Se connecter à l’organisme', icon: 'ri:login-box-line', onSelect: () => {} },
      { label: 'Modifier l’organisme', icon: 'ri:pencil-line', onSelect: () => {} },
    ] }],
    side: 'bottom',
    align: 'end',
  }, {
    trigger: () => h(CspButton, { icon: 'ri:more-2-fill', variant: 'tertiary-no-outline', size: 'sm', ariaLabel: `Actions pour ${props.row.nom}` }),
  })),
})
