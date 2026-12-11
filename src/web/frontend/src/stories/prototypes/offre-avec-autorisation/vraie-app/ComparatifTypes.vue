<script setup lang="ts">
import type { DroitsOffres } from './roles'
import { RadioGroupRoot } from 'reka-ui'
import { computed, onBeforeUnmount, reactive, ref, shallowRef, useId } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspRadio from '@/components/base/CspRadio/CspRadio.vue'
import { droitsDe, roleDe } from './roles'

// « Rôle dans l'organisme » (« Type d'utilisateur » dans l'application) en tableau comparatif (Alice, 01/12/2026), à la manière des comparateurs de forfaits : les
// types en colonnes qu'on choisit d'un clic, et les droits de chacun en lignes.
// Retour PO (Alice, 02/12/2026) : créer et publier les offres sont deux droits séparés (qui crée ne publie pas
// forcément). Ils sortent du tableau, qui ne compare plus que superviseur et agent. Sous le tableau, pour un agent, un
// choix à boutons radio (Alice, 02/12/2026) : « Rédiger les offres » ou « Rédiger et publier les
// offres », et « Aucun droit sur les offres » pour pouvoir les retirer (coché par défaut). Le superviseur a tous les droits, offres comprises.
// Le vrai formulaire (tiroirs « Ajouter un utilisateur » et « Modifier le rôle ») n'a que deux choix : le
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

const niveau = computed({
  get: () => (offres.publier ? 'publier' : offres.creer ? 'rediger' : 'aucun'),
  set: (n: string | undefined) => {
    Object.assign(offres, { creer: n === 'rediger' || n === 'publier', publier: n === 'publier' })
    appliquer()
  },
})

// Ligne « Offres d'emploi » (Alice, 02/12/2026) : oui pour le superviseur ; pour l'agent, elle suit le choix du bloc
// sous le tableau (rien, « Rédaction uniquement », ou oui pour rédiger et publier).
function offresPour(t: Type): boolean | string {
  if (t === 'superviseur') {
    return true
  }
  return offres.publier ? true : offres.creer ? 'Rédaction uniquement' : false
}

const LIGNES = computed(() => [
  ...DROITS.map(d => ({ libelle: d.libelle, valeur: (t: Type): boolean | string => d.types.includes(t) })),
  { libelle: 'Offres d\'emploi', valeur: offresPour },
])

const nom = useId()
</script>

<template>
  <Teleport
    v-if="hote"
    :to="hote"
  >
    <fieldset class="comparatif">
      <legend class="comparatif__legende">
        Rôle dans l'organisme
      </legend>
      <p class="comparatif__aide">
        Ce rôle s'applique à tout l'organisme. Le rôle dans chaque recrutement se choisit à part.
      </p>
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
          v-for="d in LIGNES"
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
            <span
              v-if="typeof d.valeur(t.id) === 'string'"
              class="cellule__texte"
            >{{ d.valeur(t.id) }}</span>
            <CspIcon
              v-else-if="d.valeur(t.id)"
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
            <span
              v-if="typeof d.valeur(t.id) !== 'string'"
              class="sr-only"
            >{{ d.valeur(t.id) ? 'Oui' : 'Non' }}</span>
          </span>
        </template>
      </div>
    </fieldset>

    <fieldset
      v-if="choisi === 'agent'"
      class="offres"
    >
      <legend class="comparatif__legende">
        Droits de l'utilisateur sur les offres d'emploi
      </legend>

      <p class="offres__texte">
        Une offre d'emploi est l'annonce d'un poste à pourvoir, publiée sur Choisir le service public pour recevoir
        des candidatures.
      </p>
      <RadioGroupRoot
        v-model="niveau"
        class="offres__choix"
      >
        <CspRadio
          value="aucun"
          label="Aucun droit sur les offres"
        />
        <CspRadio
          value="rediger"
          label="Rédiger les offres"
        />
        <CspRadio
          value="publier"
          label="Rédiger et publier les offres"
        />
      </RadioGroupRoot>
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

.comparatif__aide {
  margin: calc(-1 * var(--csp-space-2)) 0 var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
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

.cellule__texte {
  font-size: var(--csp-font-size-xs);
  text-align: center;
  color: var(--text-default-grey);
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

.offres__choix {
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
