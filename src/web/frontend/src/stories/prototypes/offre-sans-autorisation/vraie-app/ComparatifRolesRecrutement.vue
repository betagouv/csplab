<script setup lang="ts">
import { computed, onBeforeUnmount, ref, shallowRef, useId } from 'vue'
import { useRoute } from 'vue-router'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES } from '@/router/names'

// « Rôle dans le recrutement » en tableau comparatif (Alice, 02/12/2026), sur le modèle du « Type d'utilisateur »
// (`ComparatifTypes.vue`) : les rôles en colonnes qu'on choisit d'un clic, leurs missions en lignes.
// Vocabulaire (Alice, 02/12/2026) : les droits sont les accès donnés au compte d'un utilisateur, une fois pour toutes,
// dans les paramètres de l'organisme ; le rôle est ce qu'on attend d'une personne dans un recrutement donné, et se
// choisit à chaque recrutement. Le tableau parle donc de missions, pas de droits, et le tiroir de l'équipe s'appelle
// « Modifier le rôle » (« Modifier les droits d'accès » dans l'application, menu compris).
// Tiroirs « Ajouter un membre » et « Modifier le rôle » de l'équipe d'un recrutement : le proto masque les vrais
// boutons radio, affiche ce tableau à la place et coche le vrai bouton correspondant. Seuls les rôles proposés par
// l'application apparaissent (sans le droit de nommer un responsable, la colonne « Responsable » n'est pas là).
// Le tiroir est élargi pour le tableau. Le code de l'application n'est pas modifié.

type Role = 'responsable' | 'recruteur' | 'contributeur'

const ROLES: { id: Role, nom: string, description: string }[] = [
  { id: 'responsable', nom: 'Responsable', description: 'Pilote le recrutement.' },
  { id: 'recruteur', nom: 'Recruteur', description: 'Fait avancer les candidatures.' },
  { id: 'contributeur', nom: 'Contributeur', description: 'Donne son avis sur les candidatures.' },
]

// Ce qu'on attend de chaque rôle dans le recrutement (d'après les descriptions des rôles dans l'application).
const MISSIONS: { libelle: string, roles: Role[] }[] = [
  { libelle: 'Prendre connaissance des candidatures', roles: ['responsable', 'recruteur', 'contributeur'] },
  { libelle: 'Donner son avis dans des notes', roles: ['responsable', 'recruteur', 'contributeur'] },
  { libelle: 'Faire avancer les candidatures d\'une étape à l\'autre', roles: ['responsable', 'recruteur'] },
  { libelle: 'Échanger avec les candidats', roles: ['responsable', 'recruteur'] },
  { libelle: 'Mener le processus de recrutement', roles: ['responsable', 'recruteur'] },
  { libelle: 'Définir les étapes du recrutement', roles: ['responsable'] },
  { libelle: 'Composer l\'équipe de recrutement', roles: ['responsable'] },
]

const LEGENDE = 'Rôle dans le recrutement'
const TITRE_APP = 'Modifier les droits d\'accès'
const TITRE = 'Modifier le rôle'

const route = useRoute()

/** Remplace le texte d'un élément s'il vaut exactement `avant` (texte posé par l'application). */
function renommer(el: Element | null | undefined, avant: string, apres: string) {
  const texte = el && [...el.childNodes].find(n => n.nodeType === Node.TEXT_NODE && n.nodeValue?.trim() === avant)
  if (texte) {
    texte.nodeValue = apres
  }
}

/** Équipe d'un recrutement : « Modifier les droits d'accès » devient « Modifier le rôle » (menu « … » et tiroir). */
function renommerTitres() {
  if (route.name !== RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.equipe) {
    return
  }
  for (const el of document.querySelectorAll('[role="menuitem"], [role="menuitem"] *, .csp-drawer__title')) {
    renommer(el, TITRE_APP, TITRE)
  }
}

// --- Emplacement : à la place du groupe de boutons radio « Rôle dans le recrutement » d'un tiroir ouvert ---
const hote = shallowRef<HTMLElement | null>(null)
const groupe = shallowRef<HTMLElement | null>(null)
const choisi = ref<Role>('recruteur')
const proposes = ref<Role[]>([])

function placer() {
  renommerTitres()
  const fieldset = [...document.querySelectorAll<HTMLElement>('.csp-drawer fieldset.csp-radio-group')]
    .find(f => f.querySelector('legend')?.textContent?.trim() === LEGENDE)
  if (!fieldset) {
    hote.value = null
    groupe.value = null
    return
  }
  if (groupe.value === fieldset && hote.value?.isConnected) {
    return
  }
  groupe.value = fieldset
  fieldset.style.display = 'none'
  const el = document.createElement('div')
  el.className = 'comparatif-hote'
  fieldset.after(el)
  // Tiroir élargi pour le tableau (taille « xl » du design system).
  fieldset.closest<HTMLElement>('.csp-drawer')?.style.setProperty('--base-drawer-width', '42rem')
  proposes.value = ROLES.map(r => r.id).filter(id => fieldset.querySelector(`[role="radio"][value="${id}"]`))
  const reel = fieldset.querySelector('[role="radio"][aria-checked="true"]')?.getAttribute('value') as Role | null
  choisi.value = reel && proposes.value.includes(reel) ? reel : proposes.value[0] ?? 'recruteur'
  hote.value = el
}
const observateur = new MutationObserver(placer)
observateur.observe(document.body, { childList: true, subtree: true })
placer()
onBeforeUnmount(() => observateur.disconnect())

function choisir(r: Role) {
  choisi.value = r
  groupe.value?.querySelector<HTMLElement>(`[role="radio"][value="${r}"]`)?.click()
}

const colonnes = computed(() => ROLES.filter(r => proposes.value.includes(r.id)))
const nom = useId()
</script>

<template>
  <Teleport
    v-if="hote"
    :to="hote"
  >
    <fieldset class="comparatif">
      <legend class="comparatif__legende">
        {{ LEGENDE }}
      </legend>
      <p class="comparatif__aide">
        Le rôle définit la mission de la personne dans ce recrutement ; il peut être différent d'un recrutement à
        l'autre.
      </p>
      <div
        class="comparatif__grille"
        :style="{ gridTemplateColumns: `minmax(9rem, 1.2fr) repeat(${colonnes.length}, minmax(0, 1fr))` }"
      >
        <span class="comparatif__coin" />
        <label
          v-for="r in colonnes"
          :key="r.id"
          class="type"
          :class="{ 'type--choisi': choisi === r.id }"
        >
          <span class="type__tete">
            <input
              type="radio"
              class="type__radio"
              :name="nom"
              :value="r.id"
              :checked="choisi === r.id"
              @change="choisir(r.id)"
            >
            <span class="type__nom">{{ r.nom }}</span>
          </span>
          <span class="type__description">{{ r.description }}</span>
        </label>

        <template
          v-for="(d, i) in MISSIONS"
          :key="d.libelle"
        >
          <span class="droit">{{ d.libelle }}</span>
          <span
            v-for="r in colonnes"
            :key="r.id"
            class="cellule"
            :class="{ 'cellule--choisie': choisi === r.id, 'cellule--derniere': i === MISSIONS.length - 1 }"
            @click="choisir(r.id)"
          >
            <CspIcon
              v-if="d.roles.includes(r.id)"
              name="ri:check-line"
              :size="20"
              class="cellule__oui"
              aria-hidden="true"
            />
            <span
              v-else
              class="cellule__non"
              aria-hidden="true"
            >—</span>
            <span class="sr-only">{{ d.roles.includes(r.id) ? 'Oui' : 'Non' }}</span>
          </span>
        </template>
      </div>
    </fieldset>
  </Teleport>
</template>

<style scoped lang="scss">
// Mêmes styles que le tableau des types d'utilisateur (ComparatifTypes.vue).
.comparatif {
  margin: 0;
  padding: 0;
  border: 0;
}

.comparatif__legende {
  margin-bottom: var(--csp-space-3);
  padding: 0;
  font-size: 1rem;
  font-weight: 700;
  color: var(--text-title-grey);
}

.comparatif__aide {
  margin: calc(-1 * var(--csp-space-2)) 0 var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.comparatif__grille {
  display: grid;
}

.type {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  margin: 0 var(--csp-space-1);
  padding: var(--csp-space-3);
  border: 1px solid var(--border-default-grey);
  border-bottom: 0;
  cursor: pointer;
}

.type--choisi {
  border: 2px solid var(--border-active-blue-france);
  border-bottom: 0;
  background: var(--background-alt-blue-france);
}

.type__tete {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  align-items: flex-start;
}

.type__radio {
  width: 1.125rem;
  height: 1.125rem;
  margin: 0;
  accent-color: var(--background-active-blue-france);
}

.type__nom {
  font-weight: 700;
  color: var(--text-title-grey);
}

.type__description {
  font-size: var(--csp-font-size-xs);
  line-height: 1.4;
  color: var(--text-mention-grey);
}

.droit {
  display: flex;
  align-items: center;
  padding: var(--csp-space-2) var(--csp-space-2) var(--csp-space-2) 0;
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);
}

.cellule {
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 var(--csp-space-1);
  padding: var(--csp-space-2);
  border-top: 1px solid var(--border-default-grey);
  border-right: 1px solid var(--border-default-grey);
  border-left: 1px solid var(--border-default-grey);
  cursor: pointer;
}

.cellule--choisie {
  border-right: 2px solid var(--border-active-blue-france);
  border-left: 2px solid var(--border-active-blue-france);
  background: var(--background-alt-blue-france);
}

// Dernière ligne : on ferme le bas des colonnes.
.cellule--derniere {
  border-bottom: 1px solid var(--border-default-grey);
}

.cellule--choisie.cellule--derniere {
  border-bottom: 2px solid var(--border-active-blue-france);
}

.cellule__oui {
  color: var(--text-default-success);
}

.cellule__non {
  color: var(--text-disabled-grey);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
</style>
