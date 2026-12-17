<script setup lang="ts">
import type { Evenement, Offre } from './store'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspFiltersDrawer from '@/components/base/CspFiltersDrawer/CspFiltersDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import { aujourdhui, dateTri, plusJours } from './store'

// Historique d'activité de l'offre, d'après la maquette « Organisme - Historique d'activité » (Figma, pas encore
// développée ; Alice, 30/11/2026) : « N activités récentes » et Filtres ; chaque ligne = icône, « Auteur a fait… », date
// JJ/MM/AAAA à HHhMM ; une modification de plusieurs champs se déplie (« Déplier / Replier »).
const props = defineProps<{ offre: Offre }>()

type Type = 'creation' | 'autorisation' | 'publication' | 'modification' | 'pause' | 'archivage' | 'autre'
const TYPES: { id: Type, label: string, icone: string }[] = [
  { id: 'creation', label: 'Création', icone: 'ri:file-add-line' },
  { id: 'autorisation', label: 'Autorisation de recrutement', icone: 'ri:shield-check-line' },
  { id: 'modification', label: 'Modification', icone: 'ri:edit-line' },
  { id: 'publication', label: 'Publication et multidiffusion', icone: 'ri:send-plane-line' },
  { id: 'pause', label: 'Mise en pause et retrait', icone: 'ri:stop-circle-line' },
  { id: 'archivage', label: 'Archivage', icone: 'ri:archive-line' },
  { id: 'autre', label: 'Autres', icone: 'ri:history-line' },
]

interface Ligne { type: Type, action: string, champs: string[] }
// Le texte du journal (« Offre publiée sur X ») devient une phrase avec l'auteur (« a publié l'offre sur X »).
const REGLES: [RegExp, Type, (m: RegExpExecArray) => string][] = [
  [/^Offre créée par duplication de (.+)$/, 'creation', m => `a créé l'offre par duplication de ${m[1]}`],
  [/^Offre créée/, 'creation', () => 'a créé l\'offre'],
  [/^Offre téléversée \((.+)\)$/, 'creation', m => `a téléversé l'offre (${m[1]})`],
  // Offre versée automatiquement par API (sans auteur, Alice 01/12/2026).
  [/^Offre versée par API/, 'creation', () => 'a versé l\'offre par API'],
  [/^Offre publiée du (.+) au (.+) sur (.+)$/, 'publication', m => `a publié l'offre sur ${m[3]}, du ${m[1]} au ${m[2]}`],
  [/^Offre publiée sur (.+)$/, 'publication', m => `a publié l'offre sur ${m[1]}`],
  [/^Offre remise en ligne (.+)$/, 'publication', m => `a remis l'offre en ligne ${m[1]}`],
  [/^Publication prolongée (.+)$/, 'publication', m => `a prolongé la publication ${m[1]}`],
  [/^Publication arrêtée : (.+)$/, 'pause', m => `a arrêté la publication sur ${m[1]}`],
  [/^Offre mise en pause$/, 'pause', () => 'a mis l\'offre en pause'],
  [/^Offre retirée/, 'pause', () => 'a retiré l\'offre'],
  // Autorisation de recrutement (Alice, 16/12/2026) : une phrase avec l'auteur, sans le répéter.
  [/^Autorisation demandée \((.+)\)$/, 'autorisation', m => `a demandé l'autorisation de recrutement (${m[1]})`],
  [/^Demande d'autorisation retirée$/, 'autorisation', () => 'a retiré la demande d\'autorisation'],
  [/^Autorisation accordée par [^(]+\(([^)]+)\)(.*)$/, 'autorisation', m => `a donné son accord (${m[1]})${m[2]}`],
  [/^Correction demandée par [^(]+\(([^)]+)\) : (.+)$/, 'autorisation', m => `a demandé une correction (${m[1]}) : ${m[2]}`],
  [/^Recrutement refusé par [^(]+\(([^)]+)\) : (.+)$/, 'autorisation', m => `a refusé le recrutement (${m[1]}) : ${m[2]}`],
  [/^Offre archivée$/, 'archivage', () => 'a archivé l\'offre'],
]
function lire(texte: string): Ligne {
  const modif = /^« (.+) » modifié(?: : (.+))?$/.exec(texte)
  if (modif) {
    return { type: 'modification', action: `a modifié « ${modif[1]} »`, champs: modif[2] ? modif[2].split(', ') : [] }
  }
  for (const [re, type, phrase] of REGLES) {
    const m = re.exec(texte)
    if (m) {
      return { type, action: phrase(m), champs: [] }
    }
  }
  return { type: /retrait/i.test(texte) ? 'pause' : 'autre', action: texte, champs: [] }
}

// « 26/11/2026 », « 30/11/2026 à 09h12 » (quand l'heure est connue).
function quand(date: string): string {
  const heure = /(\d{2}):(\d{2})$/.exec(date)
  const iso = date.startsWith('Aujourd') ? aujourdhui() : date.startsWith('Hier') ? plusJours(aujourdhui(), -1) : dateTri(date)
  const jour = /^\d{4}-\d{2}-\d{2}$/.test(iso) ? iso.split('-').reverse().join('/') : date
  return heure ? `${jour} à ${heure[1]}h${heure[2]}` : jour
}

const evenements = computed(() => [...props.offre.historique].reverse().map((e: Evenement, i) => ({ ...e, i, ...lire(e.texte) })))

// --- Filtres : types d'événement, auteur de l'action ---
const tiroir = ref(false)
const typesBrouillon = ref<Type[]>([])
const auteurBrouillon = ref('tous')
const types = ref<Type[]>([])
const auteur = ref('tous')
const AUTEURS = computed(() => [
  { value: 'tous', label: 'Tous les auteurs' },
  ...[...new Set(props.offre.historique.map(e => e.par ?? 'Automatique'))].sort().map(a => ({ value: a, label: a })),
])
function ouvrirFiltres() {
  typesBrouillon.value = [...types.value]
  auteurBrouillon.value = auteur.value
  tiroir.value = true
}
function appliquer() {
  types.value = [...typesBrouillon.value]
  auteur.value = auteurBrouillon.value
  tiroir.value = false
}
function reinitialiser() {
  typesBrouillon.value = []
  auteurBrouillon.value = 'tous'
  types.value = []
  auteur.value = 'tous'
}
function cocher(t: Type, v: boolean) {
  typesBrouillon.value = v ? [...typesBrouillon.value, t] : typesBrouillon.value.filter(x => x !== t)
}
const nbFiltres = computed(() => types.value.length + (auteur.value === 'tous' ? 0 : 1))
const visibles = computed(() => evenements.value.filter(e => (!types.value.length || types.value.includes(e.type))
  && (auteur.value === 'tous' || (e.par ?? 'Automatique') === auteur.value)))

// --- Modifications de plusieurs champs : dépliables ---
const deplies = ref<number[]>([])
function basculer(i: number) {
  deplies.value = deplies.value.includes(i) ? deplies.value.filter(x => x !== i) : [...deplies.value, i]
}
const icone = (t: Type) => TYPES.find(x => x.id === t)!.icone
</script>

<template>
  <section
    class="historique"
    aria-labelledby="historique-titre"
  >
    <header>
      <h2
        id="historique-titre"
        class="historique__titre"
      >
        Historique d'activité
      </h2>
      <p class="historique__aide">
        Retrouvez les actions effectuées sur l'offre : création, modifications, publication et diffusion, et qui les a faites.
      </p>
    </header>

    <div class="historique__barre">
      <p class="historique__compte">
        {{ visibles.length }} activité{{ visibles.length > 1 ? 's récentes' : ' récente' }}
      </p>
      <CspButton
        :label="nbFiltres ? `Filtres (${nbFiltres})` : 'Filtres'"
        variant="tertiary"
        size="sm"
        icon="ri:filter-line"
        is-icon-left
        @click="ouvrirFiltres"
      />
      <button
        v-if="nbFiltres"
        type="button"
        class="historique__lien"
        @click="reinitialiser"
      >
        Réinitialiser
      </button>
    </div>

    <ol
      v-if="visibles.length"
      class="liste"
    >
      <li
        v-for="e in visibles"
        :key="e.i"
        class="liste__item"
      >
        <CspIcon
          :name="icone(e.type)"
          :size="16"
          class="liste__icone"
          aria-hidden="true"
        />
        <div class="liste__contenu">
          <p class="liste__phrase">
            <template v-if="e.par">
              <span class="liste__auteur">{{ e.par }}</span>
              {{ e.champs.length > 1 ? `a modifié ${e.champs.length} champs de ${e.action.replace('a modifié ', '')}` : e.champs.length === 1 ? `${e.action} : ${e.champs[0]}` : e.action }}
            </template>
            <template v-else>
              {{ e.texte }} <span class="liste__auteur">(automatique)</span>
            </template>
            <button
              v-if="e.champs.length > 1"
              type="button"
              class="historique__lien liste__deplier"
              :aria-expanded="deplies.includes(e.i)"
              @click="basculer(e.i)"
            >
              {{ deplies.includes(e.i) ? 'Replier' : 'Déplier' }}
              <CspIcon
                :name="deplies.includes(e.i) ? 'ri:arrow-up-s-line' : 'ri:arrow-down-s-line'"
                :size="14"
              />
            </button>
          </p>
          <time
            class="liste__date"
            :title="e.date"
          >{{ quand(e.date) }}</time>
          <ul
            v-if="e.champs.length > 1 && deplies.includes(e.i)"
            class="sous-liste"
          >
            <li
              v-for="c in e.champs"
              :key="c"
            >
              <span class="liste__auteur">{{ e.par }}</span> a modifié {{ c }}
            </li>
          </ul>
        </div>
      </li>
    </ol>
    <p
      v-else
      class="historique__vide"
    >
      Aucune activité ne correspond aux filtres.
    </p>

    <CspFiltersDrawer
      v-model:open="tiroir"
      :can-reset="nbFiltres > 0 || typesBrouillon.length > 0 || auteurBrouillon !== 'tous'"
      @apply="appliquer"
      @reset="reinitialiser"
    >
      <fieldset class="filtres">
        <legend class="filtres__legende">
          Types d'événement
        </legend>
        <CspCheckbox
          v-for="t in TYPES"
          :key="t.id"
          :model-value="typesBrouillon.includes(t.id)"
          :label="t.label"
          @update:model-value="(v?: boolean) => cocher(t.id, Boolean(v))"
        />
      </fieldset>
      <CspSelect
        v-model="auteurBrouillon"
        label="Auteur de l'action"
        :options="AUTEURS"
      />
    </CspFiltersDrawer>
  </section>
</template>

<style scoped lang="scss">
.historique {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  margin-top: var(--csp-space-4);
}

.historique__titre {
  margin: 0;
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--text-title-grey);
}

.historique__aide {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.historique__barre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
}

.historique__compte {
  flex: 1;
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.historique__lien {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-xs);
  color: var(--text-action-high-blue-france);
  cursor: pointer;

  &:hover {
    text-decoration: underline;
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.historique__vide {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.liste__item {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-3);
}

.liste__icone {
  flex-shrink: 0;
  margin-top: 2px;
  color: var(--text-mention-grey);
}

.liste__contenu {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.liste__phrase {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  line-height: 1.5;
  color: var(--text-default-grey);
}

.liste__auteur {
  color: var(--text-mention-grey);
}

.liste__deplier {
  margin-left: var(--csp-space-3);
}

.liste__date {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.sous-liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: var(--csp-space-2) 0 0;
  padding: 0 0 0 var(--csp-space-3);
  border-left: 1px solid var(--border-default-grey);
  list-style: none;
  font-size: var(--csp-font-size-sm);
}

.filtres {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0 0 var(--csp-space-4);
  padding: 0;
  border: 0;
}

.filtres__legende {
  margin-bottom: var(--csp-space-2);
  font-size: var(--csp-font-size-sm);
  font-weight: 700;
}
</style>
