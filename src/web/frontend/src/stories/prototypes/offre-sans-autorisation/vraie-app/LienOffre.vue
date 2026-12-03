<script setup lang="ts">
import { computed, onBeforeUnmount, shallowRef, watch } from 'vue'
import { useRoute } from 'vue-router'
import { offreDe } from './donnees'
import { pointDeRoute } from './parametres-recrutement'

// Page d'un recrutement : « Voir l'offre » au bout de la ligne d'informations, sous le titre (Alice, 03/12/2026). C'est le
// pendant du lien « N candidatures » de la page de l'offre, au même endroit. Pas dans les Paramètres du recrutement.
const emit = defineEmits<{ ouvrir: [id: string] }>()
const route = useRoute()
const offre = computed(() => (pointDeRoute(route.name) ? undefined : offreDe(String(route.params.recrutementUuid ?? ''))))

const hote = shallowRef<HTMLElement | null>(null)
function placer() {
  const liste = offre.value && document.querySelector<HTMLElement>('.vraies-pages__main .csp-page-header__subtitle .csp-meta-list')
  if (!liste) {
    hote.value = null
    return
  }
  if (hote.value?.isConnected && hote.value.parentElement === liste) {
    return
  }
  const el = document.createElement('li')
  liste.append(el)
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
// Même lien que « N candidatures » sur la page de l'offre.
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
