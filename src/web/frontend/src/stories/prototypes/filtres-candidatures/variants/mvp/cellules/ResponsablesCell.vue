<script setup lang="ts">
import type { Offre } from '../store'
import { computed } from 'vue'
import { personneDe } from '../../../../superviseurs-organismes/data/organismes'
import ListePersonnes from '../../../../superviseurs-organismes/shared/ListePersonnes.vue'
import { responsables } from '../suivi'

// Colonne « Responsable » : mêmes règles que les superviseurs (Alice, 01/12/2026) : une ligne par personne, compte
// créé ou invitation en attente, deux au plus puis « +X ». La liste complète reste au survol du « +X » (PO, L7).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const personnes = computed(() => responsables(props.row).map(personneDe))
</script>

<template>
  <ListePersonnes
    :personnes="personnes"
    quoi="responsables"
    detail-au-survol
  >
    —
  </ListePersonnes>
</template>
