<script setup lang="ts">
import type { Organisme } from '../data/organismes'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import ListePersonnes from './ListePersonnes.vue'

// Colonne « Superviseurs » (règles d'Alice, 01/12/2026). Sans superviseur : bouton « Ajouter un superviseur ».
defineOptions({ inheritAttrs: false })

defineProps<{ row: Organisme }>()
</script>

<template>
  <ListePersonnes
    :personnes="row.superviseurs"
    quoi="superviseurs"
  >
    <CspButton
      label="Ajouter un superviseur"
      icon="ri:user-add-line"
      is-icon-left
      variant="secondary"
      size="sm"
    />
  </ListePersonnes>
</template>
