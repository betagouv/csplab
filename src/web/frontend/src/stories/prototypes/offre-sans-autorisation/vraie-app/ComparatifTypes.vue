<script setup lang="ts">
import type { DroitsOffres } from './roles'
import { onBeforeUnmount, reactive, ref, shallowRef, useId } from 'vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { droitsDe, roleDe } from './roles'

// « Type d'utilisateur » en tableau comparatif (Alice, 01/12/2026), à la manière des comparateurs de forfaits : les
// types en colonnes qu'on choisit d'un clic, et les droits de chacun en lignes.
// Retour PO (Alice, 02/12/2026) : créer et publier les offres sont deux droits séparés (qui crée ne publie pas
// forcément). Ils sortent du tableau, qui ne compare plus que superviseur et agent, et deviennent deux cases à cocher
// sous le tableau, pour un agent. Le superviseur a tous les droits, offres comprises.
// Le vrai formulaire (tiroirs « Ajouter un utilisateur » et « Modifier les droits d'accès ») n'a que deux choix : le
// proto y ajoute un rôle par combinaison de droits (`roles.ts`), masque les boutons radio, affiche ce tableau à la
// place et coche le vrai bouton correspondant. Le tiroir est élargi pour le tableau. Le code de l'application n'est
// pas modifié.

type Type = 'superviseur' | 'agent'

const TYPES: { id: Type, nom: string, description: string }[] = [
  { id: 'superviseur', nom: 'Superviseur', description: 'A tous les droits sur l\'organisme.' },
  { id: 'agent', nom: 'Agent', description: 'Participe aux recrutements auxquels il est rattaché.' },
]

const DROITS: { libelle: string, types: Type[] }[] = [
  { libelle: 'Accéder à l\'espace de l\'organisme', types: ['agent', 'superviseur'] },
  { libelle: 'Participer aux recrutements auxquels il est rattaché', types: ['agent', 'superviseur'] },
  { libelle: 'Inviter des utilisateurs', types: ['superviseur'] },
  { libelle: 'Attribuer les responsables des recrutements', types: ['superviseur'] },
  { libelle: 'Paramétrer l\'organisme (étapes, étiquettes)', types: ['superviseur'] },
]

// --- Emplacement : à la place du groupe de boutons radio « Type d'utilisateur » d'un tiroir ouvert ---
const hote = shallowRef<HTMLElement | null>(null)
const groupe = shallowRef<HTMLElement | null>(null)
const choisi = ref<Type>('agent')
const offres = reactive<DroitsOffres>({ creer: false, publier: false })

function placer() {
  const fieldset = [...document.querySelectorAll<HTMLElement>('.csp-drawer fieldset.csp-radio-group')]
    .find(f => f.querySelector('legend')?.textContent?.trim() === 'Type d\'utilisateur')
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
  const reel = fieldset.querySelector('[role="radio"][aria-checked="true"]')?.getAttribute('value') ?? 'agent'
  choisi.value = reel === 'superviseur' ? 'superviseur' : 'agent'
  Object.assign(offres, droitsDe(reel))
  hote.value = el
}
const observateur = new MutationObserver(placer)
observateur.observe(document.body, { childList: true, subtree: true })
placer()
onBeforeUnmount(() => observateur.disconnect())

/** Coche le vrai bouton radio du rôle qui correspond au type et aux droits choisis. */
function appliquer() {
  groupe.value?.querySelector<HTMLElement>(`[role="radio"][value="${roleDe(choisi.value, offres)}"]`)?.click()
}

function choisir(t: Type) {
  choisi.value = t
  appliquer()
}

function cocher(droit: keyof DroitsOffres, valeur: boolean | undefined) {
  offres[droit] = !!valeur
  appliquer()
}

const nom = useId()
</script>

<template>
  <Teleport
    v-if="hote"
    :to="hote"
  >
    <fieldset class="comparatif">
      <legend class="comparatif__legende">
        Type d'utilisateur
      </legend>
      <div class="comparatif__grille">
        <span class="comparatif__coin" />
        <label
          v-for="t in TYPES"
          :key="t.id"
          class="type"
          :class="{ 'type--choisi': choisi === t.id }"
        >
          <span class="type__tete">
            <input
              type="radio"
              class="type__radio"
              :name="nom"
              :value="t.id"
              :checked="choisi === t.id"
              @change="choisir(t.id)"
            >
            <span class="type__nom">{{ t.nom }}</span>
          </span>
          <span class="type__description">{{ t.description }}</span>
        </label>

        <template
          v-for="d in DROITS"
          :key="d.libelle"
        >
          <span class="droit">{{ d.libelle }}</span>
          <span
            v-for="t in TYPES"
            :key="t.id"
            class="cellule"
            :class="{ 'cellule--choisie': choisi === t.id }"
            @click="choisir(t.id)"
          >
            <CspIcon
              v-if="d.types.includes(t.id)"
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
            <span class="sr-only">{{ d.types.includes(t.id) ? 'Oui' : 'Non' }}</span>
          </span>
        </template>
      </div>
    </fieldset>

    <fieldset class="offres">
      <legend class="comparatif__legende">
        Offres d'emploi
      </legend>
      <p
        v-if="choisi === 'superviseur'"
        class="offres__texte"
      >
        Un superviseur crée et publie les offres d'emploi de l'organisme.
      </p>
      <template v-else>
        <p class="offres__texte">
          En plus de ses recrutements, cet agent peut :
        </p>
        <div class="offres__cases">
          <CspCheckbox
            :model-value="offres.creer"
            label="Créer et modifier des offres d'emploi"
            @update:model-value="cocher('creer', $event)"
          />
          <CspCheckbox
            :model-value="offres.publier"
            label="Publier des offres d'emploi"
            @update:model-value="cocher('publier', $event)"
          />
        </div>
      </template>
    </fieldset>
  </Teleport>
</template>

<style scoped lang="scss">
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

.comparatif__grille {
  display: grid;
  grid-template-columns: minmax(9rem, 1.2fr) repeat(2, minmax(0, 1fr));
}

// En-tête de colonne : une « carte » à choisir, comme un forfait.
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
.cellule:nth-last-child(-n + 2) {
  border-bottom: 1px solid var(--border-default-grey);
}

.cellule--choisie:nth-last-child(-n + 2) {
  border-bottom: 2px solid var(--border-active-blue-france);
}

.cellule__oui {
  color: var(--text-default-success);
}

.cellule__non {
  color: var(--text-disabled-grey);
}

.offres {
  margin: var(--csp-space-6) 0 0;
  padding: 0;
  border: 0;
}

.offres__texte {
  margin: 0 0 var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.offres__cases {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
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
