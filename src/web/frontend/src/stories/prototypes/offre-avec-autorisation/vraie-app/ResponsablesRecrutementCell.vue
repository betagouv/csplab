<script setup lang="ts">
import type { components } from '@/types/api'
import { computed } from 'vue'
import { personneDe } from '../../superviseurs-organismes/data/organismes'
import ListePersonnes from '../../superviseurs-organismes/shared/ListePersonnes.vue'

// Colonne « Responsable » de la vraie liste « Recrutements », avec les règles d'affichage d'Alice (01/12/2026).
// L'API ne donne qu'un `nom` ; un agent qui n'a pas encore créé son compte y est nommé par son courriel (#2700) :
// un nom avec « @ » est donc une invitation en attente.
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: { responsables: components['schemas']['Responsable'][] } }>()
const personnes = computed(() => props.row.responsables.map(r => personneDe(r.nom)))
</script>

<template>
  <ListePersonnes
    :personnes="personnes"
    quoi="responsables"
  >
    -
  </ListePersonnes>
</template>
