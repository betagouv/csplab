<script setup lang="ts">
// eslint-disable-next-line no-restricted-imports -- proto : reprend la section existante des étapes du recrutement
import EtapesRecrutementSection from '@/features/etapes-recrutement/components/EtapesRecrutementSection.vue'
// eslint-disable-next-line no-restricted-imports -- proto : idem
import { ETAPES_TEXTS_OFFRE } from '@/features/etapes-recrutement/constants/etape-recrutement'

// Onglet « Étapes de recrutement » des Paramètres du recrutement : la section existante, sans son en-tête de page.
defineProps<{ organismeUuid: string, recrutementUuid: string }>()
</script>

<template>
  <EtapesRecrutementSection
    :params="{ type: 'offre', organismeUuid, recrutementUuid }"
    :texts="ETAPES_TEXTS_OFFRE"
  />
</template>
