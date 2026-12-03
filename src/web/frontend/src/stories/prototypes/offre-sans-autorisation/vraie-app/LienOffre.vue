<script setup lang="ts">
import { computed, onBeforeUnmount, shallowRef, watch } from 'vue'
import { useRoute } from 'vue-router'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { offreDe } from './donnees'
import { pointDeRoute } from './parametres-recrutement'

// Page d'un recrutement : « Voir l'offre » au bout de la ligne d'informations, au même format (icône et texte), mais
// cliquable (Alice, 03/12/2026). Pour ne pas ajouter de ligne à un en-tête déjà trop haut, les informations passent sous
// le bouton « Paramètres du recrutement » (styles plus bas). Pas dans les Paramètres du recrutement.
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
  el.className = 'lien-offre'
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
      <CspIcon
        name="ri:megaphone-line"
        class="lien__icone"
      />
      <span class="lien__texte">Voir l'offre</span>
    </button>
  </Teleport>
</template>

<style scoped lang="scss">
// Mêmes taille, couleur et écart que CspMeta ; souligné pour montrer qu'on peut cliquer.
.lien {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: 0.875rem;
  line-height: 1.4;
  color: var(--text-mention-grey);
  cursor: pointer;

  &:hover {
    color: var(--text-action-high-blue-france);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.lien__icone {
  flex: none;
  width: 1em;
  height: 1em;
}

.lien__texte {
  text-decoration: underline;
  text-underline-offset: 0.2em;
}
</style>

<style lang="scss">
// Les boutons d'action restent en haut à droite, au niveau du titre, sans réserver de place sur la ligne d'informations.
.vraies-pages .csp-page-header__main-row:has(.lien-offre) {
  position: relative;

  .csp-page-header__actions {
    position: absolute;
    top: 0;
    right: var(--csp-page-container-padding-inline);
  }

  .csp-page-header__title {
    padding-right: 14.5rem;
  }
}
</style>
