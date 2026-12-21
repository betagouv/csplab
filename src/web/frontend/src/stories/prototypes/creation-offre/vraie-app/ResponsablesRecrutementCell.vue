<script setup lang="ts">
import type { Personne } from '../shared/personnes'
import type { components } from '@/types/api'
import { computed } from 'vue'
import ListePersonnes from '../shared/ListePersonnes.vue'

// Colonne « Responsable » de la vraie liste « Recrutements », avec les règles d'affichage d'Alice (01/12/2026).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: { responsables: components['schemas']['AgentSummary'][] } }>()
const personnes = computed(() => props.row.responsables.map((r): Personne => r.pending ? { compte: false, email: r.email } : { compte: true, prenom: r.prenom, nom: r.nom }))
</script>

<template>
  <ListePersonnes
    :personnes="personnes"
    quoi="responsables"
  >
    -
  </ListePersonnes>
</template>
