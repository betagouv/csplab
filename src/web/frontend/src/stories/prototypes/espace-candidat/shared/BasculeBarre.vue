<script setup lang="ts">
import { computed } from 'vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'

// Bandeau Ordinateur / Téléphone en haut de chaque écran du prototype (Alice, 30/12/2026) : il ouvre
// le même écran dans l'autre groupe de Storybook. Masqué dans l'écran « Aperçu ordinateur et
// téléphone », qui a déjà sa propre bascule.
type Appareil = 'ordinateur' | 'telephone'

const props = defineProps<{ storyId: string }>()

const PREFIXE = 'prototypes-espace-candidat-'
const GROUPES: Record<Appareil, string> = { ordinateur: 'ordinateur', telephone: 'téléphone' }
// Écrans présents dans les deux groupes ; les autres renvoient au proto complet.
const COMMUNS = ['proto-complet', 'offre-plateforme', 'offre-site-tiers', 'offre-mail', 'suivi', 'candidature-offre', 'candidature-documents', 'candidature-messages']

const appareil = computed<Appareil>(() => props.storyId.startsWith(`${PREFIXE}${GROUPES.ordinateur}--`) ? 'ordinateur' : 'telephone')
const ecran = computed(() => props.storyId.split('--')[1] ?? 'proto-complet')

// Dans Storybook, l'écran est dans un cadre dont le parent est la page de Storybook ; dans l'aperçu,
// il est dans un cadre de plus.
const dansApercu = window.parent !== window && window.parent !== window.top
const options = [
  { value: 'ordinateur' as const, label: 'Ordinateur', icon: 'ri:computer-line' },
  { value: 'telephone' as const, label: 'Téléphone', icon: 'ri:smartphone-line' },
]

function basculer(cible: Appareil) {
  if (cible === appareil.value) {
    return
  }
  const id = `${PREFIXE}${GROUPES[cible]}--${COMMUNS.includes(ecran.value) ? ecran.value : 'proto-complet'}`
  if (window.top && window.top !== window) {
    const url = new URL(window.top.location.href)
    url.searchParams.set('path', `/story/${id}`)
    window.top.location.href = url.toString()
    return
  }
  const url = new URL(window.location.href)
  url.searchParams.set('id', id)
  window.location.href = url.toString()
}
</script>

<template>
  <div
    v-if="!dansApercu"
    class="bascule-barre"
  >
    <CspSegmentedControl
      :model-value="appareil"
      legend="Voir sur"
      inline-legend
      size="sm"
      :options="options"
      @update:model-value="basculer"
    />
  </div>
</template>

<style scoped lang="scss">
.bascule-barre {
  display: flex;
  justify-content: center;
  padding: var(--csp-space-2) var(--csp-space-4);
  border-bottom: 1px solid var(--border-default-grey);
  background: var(--background-alt-grey);
}
</style>
