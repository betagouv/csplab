<script setup lang="ts">
import type { CspTableCellValue } from '@/components/base/CspDataTable/table'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'

defineOptions({ inheritAttrs: false })

defineProps<{
  row: { pending: boolean }
  value?: CspTableCellValue
}>()
</script>

<template>
  <CspBadge
    v-if="row.pending"
    label="Invitation en attente"
    size="sm"
  />
  <template v-else>
    {{ value }}
  </template>
</template>
