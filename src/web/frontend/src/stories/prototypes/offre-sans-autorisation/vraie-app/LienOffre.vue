<script setup lang="ts">
import { computed, onBeforeUnmount, shallowRef, watch } from 'vue'
import { useRoute } from 'vue-router'
import { offreDe } from './donnees'
import { pointDeRoute } from './parametres-recrutement'

// Page d'un recrutement : « Voir l'offre » à droite, sur la ligne des onglets (Alice, 03/12/2026). Sous le titre, le lien
// pouvait ajouter une ligne à un en-tête déjà trop haut ; ici il n'en ajoute jamais. Pas dans les Paramètres du recrutement.
const emit = defineEmits<{ ouvrir: [id: string] }>()
const route = useRoute()
const offre = computed(() => (pointDeRoute(route.name) ? undefined : offreDe(String(route.params.recrutementUuid ?? ''))))

const hote = shallowRef<HTMLElement | null>(null)
function placer() {
  const onglets = offre.value && document.querySelector<HTMLElement>('.vraies-pages__main .csp-page-container__tabs')
  if (!onglets) {
    hote.value = null
    return
  }
  if (hote.value?.isConnected && hote.value.parentElement === onglets) {
    return
  }
  const el = document.createElement('div')
  // Posé par-dessus la ligne des onglets, centré en hauteur : ne change pas sa taille.
  onglets.style.position = 'relative'
  Object.assign(el.style, { position: 'absolute', top: '0', bottom: '0', right: 'var(--csp-page-container-padding-inline)', display: 'flex', alignItems: 'center' })
  onglets.append(el)
  hote.value = el
}
const observateur = new MutationObserver(placer)
observateur.observe(document.body, { childList: true, subtree: true })
watch(offre, placer, { immediate: true })
onBeforeUnmount(() => observateur.disconnect())
</script>

<template>
  <Teleport
    v-if="hote && offre"
    :to="hote"
  >
    <button
      type="button"
      class="lien"
      @click="emit('ouvrir', offre.id)"
    >
      Voir l'offre
    </button>
  </Teleport>
</template>

<style scoped lang="scss">
// Même style que « N candidatures » sur la page de l'offre.
.lien {
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}
</style>
