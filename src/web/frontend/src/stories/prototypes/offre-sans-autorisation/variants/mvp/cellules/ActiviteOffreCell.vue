<script setup lang="ts">
import type { Offre } from '../store'
import { activite } from '../recrutement'
import { derniereActivite } from '../suivi'

// « Dernière activité » : depuis quand a eu lieu le dernier événement de l'offre, en relatif (« Il y a 3 jours »),
// comme dans les autres tableaux de l'app (Alice, 30/11/2026).
defineOptions({ inheritAttrs: false })
defineProps<{ row: Offre }>()
</script>

<template>
  {{ activite(derniereActivite(row)) }}
</template>
