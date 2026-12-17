<script setup lang="ts">
import type { Bilan } from './cloture'
import { useQueryCache } from '@pinia/colada'
import { computed, onBeforeUnmount, ref, shallowRef } from 'vue'
import { useRoute } from 'vue-router'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useToast } from '@/composables/ui/useToast'
import { le } from '../variants/mvp/store'
import { dateCourte } from '../variants/mvp/suivi'
import { bandeauRecrutement, bilan, clore, rouvrir } from './cloture'
import { offreDe } from './donnees'
import { dansParametresRecrutement } from './parametres-recrutement'

// Clôture d'un recrutement, parcours D (Alice, 04/12/2026, ticket 2455) : menu « … » à côté de « Paramètres du
// recrutement », fenêtre guidée (bilan, alerte, archivage de l'offre), bandeau du recrutement terminé (« Rouvrir » est
// seulement dans le menu « … »), et bandeau qui suggère de clore. Règles dans `cloture.ts`. Le code de l'application n'est pas modifié.
const route = useRoute()
const cache = useQueryCache()
const { addToast } = useToast()

const offre = computed(() => (dansParametresRecrutement(route.name) ? undefined : offreDe(String(route.params.recrutementUuid ?? ''))))
const close = computed(() => Boolean(offre.value?.recrutementClos) || offre.value?.etat === 'archivee')

// Les candidatures changent d'étape dans le kanban sans passer par le proto : on recalcule à chaque changement de page.
const version = ref(0)

// --- Emplacements : le menu après « Paramètres », les bandeaux dans l'en-tête de la page ---
const hoteMenu = shallowRef<HTMLElement | null>(null)
const hoteBandeau = shallowRef<HTMLElement | null>(null)
function placer() {
  version.value++
  const parametres = offre.value && document.querySelector<HTMLElement>('.vraies-pages__main .parametres-hote')
  if (!parametres) {
    hoteMenu.value = null
  }
  else if (!hoteMenu.value?.isConnected || hoteMenu.value.previousElementSibling !== parametres) {
    const el = document.createElement('span')
    parametres.after(el)
    hoteMenu.value = el
  }
  // Dans l'en-tête de la page, sous la ligne d'informations : l'information concerne tout le recrutement, pas seulement
  // les candidatures (Alice, 08/12/2026). Elle reste au-dessus du filet des onglets, avec de l'espace.
  const entete = offre.value && document.querySelector<HTMLElement>('.vraies-pages__main .csp-page-header__main-row')
  if (!entete) {
    hoteBandeau.value = null
  }
  else if (!hoteBandeau.value?.isConnected || hoteBandeau.value.parentElement !== entete || entete.lastElementChild !== hoteBandeau.value) {
    hoteBandeau.value?.remove()
    const el = document.createElement('div')
    el.className = 'bandeau-hote'
    entete.append(el)
    hoteBandeau.value = el
  }
}
const observateur = new MutationObserver(placer)
observateur.observe(document.body, { childList: true, subtree: true })
placer()
onBeforeUnmount(() => observateur.disconnect())

const reouverture = ref(false)
const menu = computed(() => [{
  items: [close.value
    ? { label: 'Rouvrir le recrutement', icon: 'ri:lock-unlock-line', onSelect: () => (reouverture.value = true) }
    : { label: 'Clore le recrutement', icon: 'ri:lock-line', onSelect: ouvrirCloture }],
}])

// --- Clôture guidée (variante B) : bilan, alerte du ticket, retrait de l'offre ---
const cloture = ref(false)
const chiffres = ref<Bilan>({ retenus: 0, postes: 1, enCours: 0, refusees: 0 })
const offreEnLigne = computed(() => offre.value?.etat === 'publiee')
function ouvrirCloture() {
  if (offre.value) {
    chiffres.value = bilan(offre.value)
    cloture.value = true
  }
}
const s = (n: number) => (n > 1 ? 's' : '')
const alerte = computed(() => {
  const { retenus, enCours: n } = chiffres.value
  if (!n) {
    return undefined
  }
  return retenus
    ? `${n} candidature${s(n)} en cours passer${n > 1 ? 'ont' : 'a'} à l'étape de refus. Les candidats verront «\u00A0Votre candidature n'a pas été retenue\u00A0».`
    : `Aucun candidat n'a été retenu. ${n} candidature${s(n)} ${n > 1 ? 'sont' : 'est'} encore en cours. Elle${s(n)} rester${n > 1 ? 'ont' : 'a'} à leur étape et le candidat verra le statut «\u00A0Offre close\u00A0» : «\u00A0Ce recrutement est terminé\u00A0».`
})
function confirmerCloture() {
  if (!offre.value) {
    return
  }
  const enLigne = offreEnLigne.value
  clore(offre.value)
  cloture.value = false
  void cache.invalidateQueries()
  addToast({
    variant: 'success',
    title: 'Recrutement clos',
    description: enLigne
      ? 'Il est dans les recrutements terminés. L\'offre a été retirée de Choisir le Service Public et archivée.'
      : 'Il est dans les recrutements terminés. L\'offre a été archivée.',
  })
}

// --- Rouvrir (variante B) ---
function confirmerReouverture() {
  if (offre.value) {
    rouvrir(offre.value)
  }
  reouverture.value = false
  void cache.invalidateQueries()
  addToast({ variant: 'success', title: 'Recrutement rouvert', description: 'Les candidatures peuvent de nouveau changer d\'étape.' })
}

// --- Bandeaux : recrutement terminé, ou clôture suggérée (variante C) ---
const dateFin = computed(() => {
  const o = offre.value
  return o?.recrutementClos?.le ? `le ${dateCourte(o.recrutementClos.le)}` : o?.archiveeLe ? le(o.archiveeLe) : ''
})
// Toujours affiché tant que la raison existe : pas de « Plus tard » (Alice, 04/12/2026).
const suggestion = computed(() => {
  void version.value
  return offre.value ? bandeauRecrutement(offre.value) : undefined
})
</script>

<template>
  <Teleport
    v-if="hoteMenu && offre"
    :to="hoteMenu"
  >
    <CspDropdownMenu
      :sections="menu"
      side="bottom"
      align="end"
    >
      <template #trigger>
        <CspButton
          icon="ri:more-fill"
          variant="tertiary"
          size="sm"
          aria-label="Autres actions sur le recrutement"
        />
      </template>
    </CspDropdownMenu>
  </Teleport>

  <Teleport
    v-if="hoteBandeau && offre"
    :to="hoteBandeau"
  >
    <div
      v-if="close"
      class="bandeau"
    >
      <CspIcon
        name="ri:lock-line"
        :size="18"
      />
      <p class="bandeau__texte">
        Recrutement terminé {{ dateFin }}. Les candidatures ne peuvent plus changer d'étape.
      </p>
    </div>
    <div
      v-else-if="suggestion"
      class="bandeau bandeau--suggestion"
    >
      <CspIcon
        name="ri:information-line"
        :size="18"
      />
      <p class="bandeau__texte">
        <strong v-if="suggestion.titre">{{ suggestion.titre }} · </strong>{{ suggestion.texte }}
      </p>
      <CspButton
        v-if="suggestion.clore"
        label="Clore le recrutement"
        variant="secondary"
        size="sm"
        @click="ouvrirCloture"
      />
    </div>
  </Teleport>

  <CspDialog
    v-model:open="cloture"
    title="Clore le recrutement ?"
    size="md"
  >
    <div class="cloture">
      <p class="cloture__texte">
        Le recrutement passera dans les recrutements terminés. Les candidatures ne pourront plus changer d'étape. La
        messagerie reste disponible.
      </p>
      <ul
        class="cloture__bilan"
        aria-label="Bilan des candidatures"
      >
        <li>
          <span class="cloture__nombre">{{ chiffres.retenus }} / {{ chiffres.postes }}</span>
          retenu{{ s(chiffres.retenus) }} pour {{ chiffres.postes }} poste{{ s(chiffres.postes) }} ouvert{{ s(chiffres.postes) }}
        </li>
        <li>
          <span class="cloture__nombre">{{ chiffres.enCours }}</span>
          en cours
        </li>
        <li>
          <span class="cloture__nombre">{{ chiffres.refusees }}</span>
          refusée{{ s(chiffres.refusees) }}
        </li>
      </ul>
      <CspCallout
        v-if="alerte"
        variant="warning"
        :description="alerte"
      />
      <!-- L'offre est toujours archivée à la clôture (retours PO, 04/12/2026) -->
      <p class="cloture__offre">
        <CspIcon
          name="ri:archive-line"
          :size="16"
        />
        {{ offreEnLigne ? 'L\'offre sera retirée de Choisir le Service Public et archivée.' : 'L\'offre sera archivée.' }}
      </p>
    </div>
    <template #footer>
      <CspButton
        label="Annuler"
        variant="secondary"
        @click="cloture = false"
      />
      <CspButton
        label="Clore le recrutement"
        @click="confirmerCloture"
      />
    </template>
  </CspDialog>

  <CspDialog
    v-model:open="reouverture"
    title="Rouvrir le recrutement ?"
    size="sm"
  >
    <p class="cloture__texte">
      Le recrutement reviendra dans les recrutements en cours et les candidatures pourront de nouveau changer d'étape.
      Celles passées en refus à la clôture y restent.
    </p>
    <template #footer>
      <CspButton
        label="Annuler"
        variant="secondary"
        @click="reouverture = false"
      />
      <CspButton
        label="Rouvrir le recrutement"
        @click="confirmerReouverture"
      />
    </template>
  </CspDialog>
</template>

<style scoped lang="scss">
.bandeau {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2) var(--csp-space-3);
  padding: var(--csp-space-2) var(--csp-space-4);
  border-radius: var(--csp-surface-radius);
  background: var(--background-contrast-grey);
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-grey);
}

.bandeau--suggestion {
  background: var(--background-contrast-info);
  color: var(--text-default-info);
}

.bandeau__texte {
  flex: 1;
  min-width: 16rem;
  margin: 0;
}

.cloture {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.cloture__texte {
  margin: 0;
}

.cloture__bilan {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  list-style: none;

  li {
    display: flex;
    flex-direction: column;
    padding: var(--csp-space-3);
    background: var(--background-alt-grey);
    font-size: var(--csp-font-size-sm);
    color: var(--text-mention-grey);
  }
}

.cloture__offre {
  display: flex;
  gap: var(--csp-space-2);
  align-items: center;
  margin: 0;
  font-size: var(--csp-font-size-sm);
}

.cloture__nombre {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-title-grey);
}
</style>

<style lang="scss">
// Hôte du bandeau, dernier élément de la ligne principale de l'en-tête (grille de `shared/entete.scss`) : toute la largeur,
// sous les informations.
.vraies-pages .csp-page-header__main-row > .bandeau-hote {
  grid-column: 1 / -1;
  margin-top: var(--csp-space-4);
}
</style>
