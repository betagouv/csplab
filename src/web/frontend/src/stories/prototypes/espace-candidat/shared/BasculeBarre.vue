<script setup lang="ts">
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'

// Bandeau Ordinateur / Téléphone en haut de chaque écran du prototype (Alice, 30/12/2026) : il ouvre
// le même écran dans l'autre groupe de Storybook. Masqué dans l'écran « Aperçu ordinateur et
// téléphone », qui a déjà sa propre bascule.
type Appareil = 'ordinateur' | 'telephone'

const props = defineProps<{ storyId: string }>()

// Bandeau sombre, libellé « Prototype » : on voit où il s'arrête et où l'écran commence, surtout
// sur téléphone (Alice, 30/12/2026). Sur téléphone, il tient sur une ligne : bouton icône seule.
const large = useMediaQuery('(width >= 48em)')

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
  // Écran ouvert seul, hors de Storybook (Alice, 30/12/2026) : la taille téléphone n'y est pas
  // appliquée, donc on rouvre l'écran dans Storybook.
  window.location.href = `${window.location.origin}/?path=/story/${encodeURIComponent(id)}`
}

// « Réinitialiser » (Alice, 30/12/2026) : recharge l'écran, qui repart de son état de départ
// (déconnecté pour le proto complet, données du suivi d'origine).
function reinitialiser() {
  window.location.reload()
}
</script>

<template>
  <div
    v-if="!dansApercu"
    class="bascule-barre"
  >
    <span
      class="bascule-barre__libelle"
      aria-hidden="true"
    >
      <span class="bascule-barre__icone" />
      Prototype
    </span>
    <CspSegmentedControl
      :model-value="appareil"
      legend="Voir le prototype sur"
      hide-legend
      size="sm"
      :options="options"
      @update:model-value="basculer"
    />
    <CspButton
      v-if="large"
      variant="secondary"
      size="sm"
      label="Réinitialiser"
      icon="ri:refresh-line"
      is-icon-left
      class="bascule-barre__bouton"
      title="Remettre le prototype comme au départ"
      @click="reinitialiser"
    />
    <CspButton
      v-else
      variant="secondary"
      size="sm"
      icon="ri:refresh-line"
      class="bascule-barre__bouton"
      aria-label="Réinitialiser le prototype"
      title="Remettre le prototype comme au départ"
      @click="reinitialiser"
    />
  </div>
</template>

<style scoped lang="scss">
.bascule-barre {
  display: flex;
  gap: var(--csp-space-2);
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  max-width: 100%;
  padding: var(--csp-space-2);
  background: var(--background-flat-grey);
  color: var(--text-inverted-grey);
}

.bascule-barre__libelle {
  display: flex;
  gap: var(--csp-space-1);
  align-items: center;
  margin-right: auto;
  font-size: var(--csp-font-size-xs);
  font-weight: var(--csp-font-weight-bold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.bascule-barre__icone {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: var(--background-action-high-yellow-tournesol);
}

.bascule-barre :deep(.csp-segmented__elements) {
  border-radius: 0.25rem;
  background-color: var(--background-default-grey);
}

.bascule-barre__bouton {
  margin-left: auto;
  background-color: var(--background-default-grey);
}
</style>
