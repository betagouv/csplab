<script setup lang="ts">
import type { Opportunite, StatutSuivi } from '../../data/suiviMock'
import type { OngletCandidature } from './DetailCandidatureOnglets.vue'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import { computed } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import { formaterDateLongue } from '../../data/format'
import { statutSuiviMeta } from '../../data/suiviMock'
import DetailCandidatureOnglets from './DetailCandidatureOnglets.vue'

// Ordinateur : la candidature en onglets s'ouvre dans un panneau par-dessus le suivi des
// opportunités (demande d'Alice, 19/12/2026), comme le panneau de candidature de l'ATS : titre,
// badge de statut et métadonnées dans l'en-tête, onglets dessous.
const props = defineProps<{
  opportunite: Opportunite & { statut: Exclude<StatutSuivi, 'sauvegardee'> }
  conversation?: string
  indicateur?: 'carte' | 'dsfr'
}>()
const ouvert = defineModel<boolean>('open', { required: true })
const onglet = defineModel<OngletCandidature>('onglet', { default: 'offre' })

const statut = computed(() => statutSuiviMeta[props.opportunite.statut])
const meta = computed<CspMetaItem[]>(() => [
  { label: props.opportunite.organisme, icon: 'ri:government-line', srLabel: 'Employeur' },
  {
    label: props.opportunite.deposeeLe ? `Candidature déposée le ${formaterDateLongue(props.opportunite.deposeeLe)}` : '',
    icon: 'ri:calendar-line',
    srLabel: 'Date de candidature',
  },
])
</script>

<template>
  <CspDrawer
    v-model:open="ouvert"
    class="panneau-candidature"
    size="xl"
    :title="opportunite.intitule"
    close-label="Fermer la candidature"
  >
    <template #title-end>
      <CspBadge
        class="panneau-candidature__statut"
        :label="statut.label"
        :type="statut.ton"
      />
    </template>
    <template #meta>
      <CspMetaList :items="meta" />
    </template>

    <DetailCandidatureOnglets
      :key="opportunite.id"
      v-model:onglet="onglet"
      :opportunite="opportunite"
      :conversation="conversation"
      :indicateur="indicateur"
      en-panneau
    />
  </CspDrawer>
</template>

<style lang="scss">
@use '@/styles/breakpoints' as bp;

/* Non scopé : le panneau est rendu hors de la page. Largeurs du panneau de candidature de l'ATS. */
.csp-drawer.panneau-candidature {
  @include bp.from(bp.$lg) {
    --base-drawer-width: calc(100vw - 15rem);
  }

  @include bp.from(bp.$xl) {
    --base-drawer-width: clamp(42rem, 100vw - 36rem, 90rem);
  }
}
</style>

<style scoped lang="scss">
.panneau-candidature__statut {
  align-self: center;
  margin: 0;
}
</style>
