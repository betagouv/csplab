<script setup lang="ts">
import { computed, onBeforeUnmount, shallowRef, watch } from 'vue'
import { useRoute } from 'vue-router'
import LienInfo from '../shared/LienInfo.vue'
import { offreDe } from './donnees'
import { dansParametresRecrutement } from './parametres-recrutement'
import '../shared/entete.scss'

// Page d'un recrutement : « Voir l'offre » au bout de la ligne d'informations, au même format (icône et texte), mais
// cliquable (Alice, 03/12/2026). Pour ne pas ajouter de ligne à un en-tête déjà trop haut, les informations passent sous
// le bouton « Paramètres du recrutement » (`shared/entete.scss`). Pas dans les Paramètres du recrutement.
const emit = defineEmits<{ ouvrir: [id: string] }>()
const route = useRoute()
const offre = computed(() => (dansParametresRecrutement(route.name) ? undefined : offreDe(String(route.params.recrutementUuid ?? ''))))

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
  el.className = 'infos-entete'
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
    <LienInfo
      icon="ri:megaphone-line"
      label="Voir l'offre"
      @click="emit('ouvrir', offre.id)"
    />
  </Teleport>
</template>
