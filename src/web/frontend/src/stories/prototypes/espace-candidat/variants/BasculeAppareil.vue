<script setup lang="ts">
import { computed, ref } from 'vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'

// Bascule ordinateur / téléphone (demande d'Alice, 30/12/2026) : un seul écran pour passer de l'un à
// l'autre sans le menu de Storybook. L'écran choisi est la story du groupe Ordinateur ou Téléphone,
// affichée en pleine largeur ou dans un cadre de téléphone de la taille des maquettes (390 × 844).
type Appareil = 'ordinateur' | 'telephone'

const props = withDefaults(defineProps<{ appareil?: Appareil }>(), { appareil: 'ordinateur' })

const APPAREILS: { value: Appareil, label: string, icon: string }[] = [
  { value: 'ordinateur', label: 'Ordinateur', icon: 'ri:computer-line' },
  { value: 'telephone', label: 'Téléphone', icon: 'ri:smartphone-line' },
]
const ECRANS = [
  { value: 'proto-complet', label: 'Proto complet' },
  { value: 'offre-plateforme', label: 'Offre — postuler sur la plateforme' },
  { value: 'offre-site-tiers', label: 'Offre — postuler sur un site tiers' },
  { value: 'offre-mail', label: 'Offre — postuler par mail' },
  { value: 'suivi', label: 'Suivi des opportunités' },
  { value: 'candidature-offre', label: 'Candidature — Offre' },
  { value: 'candidature-documents', label: 'Candidature — Documents' },
  { value: 'candidature-messages', label: 'Candidature — Messages' },
]

const appareil = ref<Appareil>(props.appareil)
const ecran = ref('proto-complet')
const groupe = computed(() => appareil.value === 'ordinateur' ? 'ordinateur' : 'téléphone')
// Chemin relatif : marche dans le Storybook local comme dans la preview en ligne.
const adresse = computed(() => `iframe.html?id=prototypes-espace-candidat-${groupe.value}--${ecran.value}&viewMode=story`)
</script>

<template>
  <div class="bascule">
    <div class="bascule__barre">
      <CspSegmentedControl
        v-model="appareil"
        legend="Appareil"
        hide-legend
        :options="APPAREILS"
      />
      <CspSelect
        v-model="ecran"
        class="bascule__ecran"
        label="Écran"
        size="sm"
        :options="ECRANS"
      />
    </div>
    <div
      class="bascule__scene"
      :class="`bascule__scene--${appareil}`"
    >
      <iframe
        :key="adresse"
        class="bascule__cadre"
        :src="adresse"
        :title="`Espace candidat sur ${appareil === 'ordinateur' ? 'ordinateur' : 'téléphone'}`"
      />
    </div>
  </div>
</template>

<style scoped lang="scss">
.bascule {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--background-alt-grey);
}

.bascule__barre {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: var(--csp-space-4);
  padding: var(--csp-space-3) var(--csp-space-4);
  border-bottom: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
}

.bascule__ecran {
  min-width: 18rem;
}

.bascule__scene {
  display: flex;
  flex: 1;
  justify-content: center;
  min-height: 0;
  overflow: auto;
}

.bascule__scene--telephone {
  align-items: flex-start;
  padding: var(--csp-space-6);
}

.bascule__cadre {
  display: block;
  width: 100%;
  height: 100%;
  border: 0;
  background: var(--background-default-grey);
}

.bascule__scene--telephone .bascule__cadre {
  flex-shrink: 0;
  // Écran intérieur de 390 × 844, cadre en plus.
  box-sizing: content-box;
  width: 390px;
  height: 844px;
  border: 0.75rem solid var(--text-title-grey);
  border-radius: 2.5rem;
  box-shadow: var(--csp-lifted-shadow);
}
</style>
