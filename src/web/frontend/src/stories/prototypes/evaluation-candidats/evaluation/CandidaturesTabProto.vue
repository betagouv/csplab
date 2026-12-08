<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : reprend les briques de l'écran des candidatures de l'application */
// Copie de l'onglet Candidatures de l'application (CandidaturesTabView), pour afficher la barre du proto.
import { useQuery } from '@pinia/colada'
import { computed } from 'vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import CspErrorState from '@/components/base/CspErrorState/CspErrorState.vue'
import { provideCandidaturesFilters } from '@/features/candidatures/composables/useCandidaturesFilters'
import { provideCandidaturesToolbar } from '@/features/candidatures/composables/useCandidaturesToolbar'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { useRecrutementDetail } from '@/features/recrutements/composables/useRecrutementDetail'
import CandidaturesToolbar from './CandidaturesToolbarProto.vue'

const props = withDefaults(defineProps<{
  organismeUuid: string
  recrutementUuid: string
  affichages?: boolean
}>(), { affichages: true })

const { recrutementDetail, pending: pendingDetail, error } = useRecrutementDetail(() => props)
const liste = useQuery(() => candidatureListeQuery(props))

provideCandidaturesFilters(() => liste.data.value?.etapes ?? [])
provideCandidaturesToolbar()

const loadFailed = computed(() => !pendingDetail.value && Boolean(error.value))

const isNotFound = computed(() =>
  !pendingDetail.value && !error.value && !recrutementDetail.value,
)
</script>

<template>
  <CspErrorState
    v-if="loadFailed"
    title="Une erreur est survenue lors du chargement du recrutement."
  />

  <CspEmptyState
    v-else-if="isNotFound"
    icon="ri:search-line"
    title="Recrutement introuvable"
    description="Ce recrutement n'existe pas ou n'est plus accessible."
  />

  <template v-else>
    <CandidaturesToolbar
      :organisme-uuid="organismeUuid"
      :recrutement-uuid="recrutementUuid"
      :affichages="affichages"
    />
    <router-view />
  </template>
</template>
