<script setup lang="ts">
import { selection } from './offerSelection'
</script>

<template>
  <span v-if="selection.message">{{ selection.message }}</span>
</template>
