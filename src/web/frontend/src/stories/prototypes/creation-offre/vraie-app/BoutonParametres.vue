<script setup lang="ts">
import { onBeforeUnmount, shallowRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import { PARAMETRES_RECRUTEMENT_ROUTES } from './parametres-recrutement'

// Page d'un recrutement : bouton « Paramètres » (icône réglages ; d'abord « Paramètres du recrutement ») à la place du
// menu « … » (Alice, 03 et 04/12/2026). Il ouvre la page « Paramètres du recrutement ». Le vrai bouton
// « … » est masqué et le nôtre se place juste après, dans la zone d'actions de l'en-tête.
const route = useRoute()
const router = useRouter()
const hote = shallowRef<HTMLElement | null>(null)

function placer() {
  const menu = document.querySelector<HTMLElement>('.vraies-pages__main [aria-label="Actions sur le recrutement"]')
  if (!menu) {
    hote.value = null
    return
  }
  if (hote.value?.isConnected && hote.value.parentElement === menu.parentElement) {
    return
  }
  menu.style.display = 'none'
  const el = document.createElement('span')
  // Repère pour le menu « … » de la clôture (`ClotureRecrutement.vue`), placé juste après.
  el.className = 'parametres-hote'
  menu.after(el)
  hote.value = el
}
const observateur = new MutationObserver(placer)
observateur.observe(document.body, { childList: true, subtree: true })
placer()
onBeforeUnmount(() => observateur.disconnect())

function ouvrir() {
  void router.push({
    name: PARAMETRES_RECRUTEMENT_ROUTES.etapes,
    params: { organismeUuid: route.params.organismeUuid, recrutementUuid: route.params.recrutementUuid },
  })
}
</script>

<template>
  <Teleport
    v-if="hote"
    :to="hote"
  >
    <CspButton
      label="Paramètres"
      icon="ri:settings-3-line"
      is-icon-left
      variant="tertiary"
      size="sm"
      @click="ouvrir"
    />
  </Teleport>
</template>
