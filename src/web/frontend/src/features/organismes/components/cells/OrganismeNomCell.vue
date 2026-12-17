<script setup lang="ts">
import type { OrganismesList } from '../../types'
import { ORGANISME_TAB_ROUTE_NAMES } from '@/router/names'

defineOptions({ inheritAttrs: false })

defineProps<{
  row: OrganismesList
}>()
</script>

<template>
  <RouterLink
    class="organisme-nom-cell"
    :to="{ name: ORGANISME_TAB_ROUTE_NAMES.membres, params: { organismeUuid: row.uuid } }"
  >
    {{ row.nom }}
  </RouterLink>
</template>

<style scoped lang="scss">
.organisme-nom-cell {
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
  text-decoration: none;

  &:hover {
    text-decoration: underline;
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}
</style>
