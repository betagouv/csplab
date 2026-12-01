<script setup lang="ts">
import { computed, onBeforeUnmount, ref, shallowRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES, RECRUTEMENT_ETAPES_ROUTE_NAME } from '@/router/names'
import { aProposer, points } from '../variants/mvp/pont'
import { sauvegarder } from '../variants/mvp/store'
import { offreDe } from './donnees'

// Variante « pont » : bouton compact « Préparer le recrutement · 1/2 » sur la ligne du titre du vrai écran du
// recrutement, à côté du menu « … ». Aucune hauteur ajoutée au-dessus du kanban. Il ouvre un panneau latéral avec les
// deux points ; il disparaît quand tout est fait ou après « Ne plus afficher ».
// Le vrai écran n'a pas d'emplacement prévu : le bouton est glissé dans la zone d'actions de son en-tête.
const route = useRoute()
const router = useRouter()

const recrutementUuid = computed(() => String(route.params.recrutementUuid ?? ''))
const offre = computed(() => (recrutementUuid.value ? offreDe(recrutementUuid.value) : undefined))
// Accessible sur tous les écrans du recrutement, y compris celui des étapes : on garde la vue sur ce qui reste à
// faire pendant qu'on paramètre (retour PO, 01/12/2026).
const surRecrutement = computed(() => Boolean(offre.value))
// Point en cours : celui de l'écran affiché.
const pointCourant = computed(() => (route.name === RECRUTEMENT_ETAPES_ROUTE_NAME ? 'etapes' : route.name === RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.equipe ? 'equipe' : ''))
const visible = computed(() => surRecrutement.value && aProposer(offre.value))
const liste = computed(() => (offre.value ? points(offre.value) : []))
const faits = computed(() => liste.value.filter(p => p.fait).length)
const ouvert = ref(false)

// Emplacement : un élément ajouté au début de la zone d'actions de l'en-tête, recréé si l'en-tête est redessiné.
const hote = shallowRef<HTMLElement | null>(null)
// L'écran des étapes n'a pas de zone d'actions : le bouton se place alors au bout de la ligne du titre.
function placer() {
  const actions = document.querySelector<HTMLElement>('.vraies-pages__main .csp-page-header__actions')
  const ligne = actions ? undefined : document.querySelector<HTMLElement>('.vraies-pages__main .csp-page-header__main-row')
  const parent = actions ?? ligne
  if (!parent) {
    hote.value = null
    return
  }
  if (!hote.value || !parent.contains(hote.value)) {
    // Retire l'ancien emplacement (resté dans l'en-tête quand on change d'écran : il décalait les boutons d'action).
    document.querySelectorAll('.vraies-pages__main .preparation-hote').forEach(x => x.remove())
    const el = document.createElement('span')
    el.className = 'preparation-hote'
    if (actions) {
      actions.prepend(el)
    }
    else {
      // Aligné sur le titre de la page, pas sur le bloc titre + sous-titre (Alice, 01/12/2026).
      const titre = parent.querySelector<HTMLElement>('h1')
      el.style.marginLeft = 'auto'
      el.style.alignSelf = 'flex-start'
      el.style.display = 'flex'
      el.style.alignItems = 'center'
      el.style.minHeight = titre ? `${titre.offsetHeight}px` : ''
      parent.append(el)
    }
    hote.value = el
  }
}
const observateur = new MutationObserver(placer)
observateur.observe(document.body, { childList: true, subtree: true })
placer()
onBeforeUnmount(() => observateur.disconnect())

function aller(id: string) {
  ouvert.value = false
  const params = { organismeUuid: String(route.params.organismeUuid), recrutementUuid: recrutementUuid.value }
  void router.push({ name: id === 'etapes' ? RECRUTEMENT_ETAPES_ROUTE_NAME : RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.equipe, params })
}

function masquer() {
  if (offre.value?.preparation) {
    offre.value.preparation.masquee = true
    sauvegarder()
  }
  ouvert.value = false
}
</script>

<template>
  <Teleport
    v-if="visible && hote"
    :to="hote"
  >
    <CspButton
      :label="`Préparer le recrutement · ${faits}/${liste.length}`"
      icon="ri:list-check-3"
      is-icon-left
      variant="secondary"
      size="sm"
      @click="ouvert = true"
    />
  </Teleport>
  <CspDrawer
    v-model:open="ouvert"
    title="Préparer le recrutement"
    description="Le recrutement est déjà prêt à recevoir des candidatures. Ajustez-le quand vous le souhaitez."
    size="md"
  >
    <ul class="points">
      <li
        v-for="p in liste"
        :key="p.id"
        class="point"
      >
        <CspIcon
          :name="p.fait ? 'ri:checkbox-circle-fill' : 'ri:checkbox-blank-circle-line'"
          :size="20"
          class="point__etat"
          :class="{ 'point__etat--fait': p.fait }"
        />
        <div class="point__corps">
          <p class="point__titre">
            {{ p.titre }}
            <span
              v-if="p.id === pointCourant"
              class="point__ici"
            >Vous êtes ici</span>
          </p>
          <p class="point__texte">
            {{ p.etat }}
          </p>
          <p class="point__invitation">
            {{ p.invitation }}
          </p>
          <CspButton
            v-if="p.id !== pointCourant"
            :label="p.action"
            variant="tertiary"
            size="sm"
            icon="ri:arrow-right-line"
            @click="aller(p.id)"
          />
        </div>
      </li>
    </ul>
    <template #footer>
      <CspButton
        label="Ne plus afficher"
        variant="tertiary-no-outline"
        @click="masquer"
      />
    </template>
  </CspDrawer>
</template>

<style scoped lang="scss">
.points {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
  margin: 0;
  padding: 0;
  list-style: none;
}

.point {
  display: flex;
  gap: var(--csp-space-3);
}

.point__etat {
  flex-shrink: 0;
  color: var(--text-mention-grey);
}

.point__etat--fait {
  color: var(--text-default-success);
}

.point__corps {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);

  p {
    margin: 0;
  }
}

.point__titre {
  font-weight: 700;
}

.point__ici {
  margin-left: var(--csp-space-2);
  font-size: var(--csp-font-size-xs);
  font-weight: 400;
  color: var(--text-mention-grey);
}

.point__invitation {
  color: var(--text-mention-grey);
  font-size: var(--csp-font-size-sm);
}
</style>
