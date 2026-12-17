<script setup lang="ts">
import { useQuery } from '@pinia/colada'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
// eslint-disable-next-line no-restricted-imports -- proto : copie de l'onglet du vrai écran
import { provideCandidaturesToolbar } from '@/features/candidatures/composables/useCandidaturesToolbar'
// eslint-disable-next-line no-restricted-imports -- proto : copie de l'onglet du vrai écran
import { candidatureListeQuery } from '@/features/candidatures/queries'
import BarreCandidatures from './BarreCandidatures.vue'
import { fournirFiltres, reglages } from './filtres'
import FiltresActifs from './FiltresActifs.vue'

// Onglet « Candidatures » d'un recrutement (copie de CandidaturesTabView), avec les filtres du ticket
// betagouv/csplab#2824. Les vues Kanban et Liste sont celles de l'application.
const props = defineProps<{ organismeUuid: string, recrutementUuid: string }>()

const liste = useQuery(() => candidatureListeQuery(props))
const { actifs, aucunResultat, reset } = fournirFiltres(() => liste.data.value)
provideCandidaturesToolbar()
const enTags = computed(() => reglages.affichage === 'tags' && actifs.value.length > 0)
</script>

<template>
  <BarreCandidatures
    :organisme-uuid="organismeUuid"
    :recrutement-uuid="recrutementUuid"
  />
  <FiltresActifs v-if="enTags" />
  <div
    role="status"
    class="aucun"
    :class="{ 'aucun--visible': aucunResultat }"
  >
    <template v-if="aucunResultat">
      Aucune candidature ne correspond à vos filtres.
      <CspButton
        v-if="!enTags"
        label="Réinitialiser les filtres"
        variant="tertiary-no-outline"
        size="sm"
        icon="ri:refresh-line"
        is-icon-left
        @click="reset"
      />
    </template>
  </div>
  <router-view />
</template>

<style scoped lang="scss">
.aucun--visible {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
  margin-bottom: var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
}
</style>
