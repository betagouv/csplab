<script setup lang="ts">
import { computed, ref, useAttrs, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspPopover from '@/components/base/CspPopover/CspPopover.vue'
import { aujourdhui } from './store'

// Date saisie au format JJ-MM-AAAA (retour PO, 26/11/2026), gardée en AAAA-MM-JJ dans les données.
// Sélecteur de date (Alice, 30/11/2026) : un bouton calendrier à côté du champ ouvre un mois à choisir. Calendrier propre
// au proto (le kit n'en a pas encore) ; on peut toujours taper la date.
// Les autres attributs (label, hint, error…) passent au champ.
defineOptions({ inheritAttrs: false })
// Raccourcis proposés en haut du calendrier, ex. « 1 mois » (Alice, 10/12/2026) : on choisit un raccourci ou une date.
const props = defineProps<{ raccourcis?: { label: string, date: string }[] }>()
const model = defineModel<string>({ default: '' })
const attrs = useAttrs()
const libelle = computed(() => String(attrs.label ?? 'la date').toLowerCase())

const versTexte = (iso: string) => (/^\d{4}-\d{2}-\d{2}$/.test(iso) ? iso.split('-').reverse().join('-') : iso)
function versIso(t: string): string {
  const m = /^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$/.exec(t.trim())
  return m ? `${m[3]}-${m[2]!.padStart(2, '0')}-${m[1]!.padStart(2, '0')}` : ''
}
const texte = ref(versTexte(model.value))
watch(model, (v) => {
  if (versIso(texte.value) !== v) {
    texte.value = versTexte(v)
  }
})
function saisir(t: string | number | undefined) {
  texte.value = String(t ?? '')
  model.value = versIso(texte.value)
}

// --- Calendrier ---
const ouvert = ref(false)
const iso = (a: number, m: number, j: number) => `${a}-${String(m + 1).padStart(2, '0')}-${String(j).padStart(2, '0')}`
const mois = ref({ a: 0, m: 0 })
watch(ouvert, (v) => {
  if (v) {
    const base = model.value || aujourdhui()
    mois.value = { a: Number(base.slice(0, 4)), m: Number(base.slice(5, 7)) - 1 }
  }
})
const titreMois = computed(() => new Date(mois.value.a, mois.value.m, 1).toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' }))
function changerMois(n: number) {
  const d = new Date(mois.value.a, mois.value.m + n, 1)
  mois.value = { a: d.getFullYear(), m: d.getMonth() }
}
const JOURS = ['L', 'M', 'M', 'J', 'V', 'S', 'D']
// Cases du mois, la semaine commençant le lundi ; des cases vides avant le 1er.
type Case = { j: number, date: string } | null
const cases = computed<Case[]>(() => {
  const { a, m } = mois.value
  const decalage = (new Date(a, m, 1).getDay() + 6) % 7
  const nb = new Date(a, m + 1, 0).getDate()
  const liste: Case[] = []
  for (let i = 0; i < decalage; i++) {
    liste.push(null)
  }
  for (let j = 1; j <= nb; j++) {
    liste.push({ j, date: iso(a, m, j) })
  }
  return liste
})
function choisir(date: string) {
  model.value = date
  texte.value = versTexte(date)
  ouvert.value = false
}
const longue = (date: string) => new Date(`${date}T12:00:00`).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })
</script>

<template>
  <div class="champ-date">
    <CspInput
      v-bind="$attrs"
      class="champ-date__saisie"
      :model-value="texte"
      placeholder="JJ-MM-AAAA"
      @update:model-value="saisir"
    />
    <CspPopover
      v-model:open="ouvert"
      align="end"
    >
      <template #trigger>
        <CspButton
          class="champ-date__bouton"
          icon="ri:calendar-line"
          variant="secondary"
          :aria-label="`Choisir ${libelle} dans le calendrier`"
          title="Ouvrir le calendrier"
        />
      </template>
      <div
        class="calendrier"
        role="dialog"
        :aria-label="`Calendrier : ${libelle}`"
      >
        <div
          v-if="props.raccourcis?.length"
          class="calendrier__raccourcis"
        >
          <CspButton
            v-for="r in props.raccourcis"
            :key="r.label"
            :label="r.label"
            :variant="r.date === model ? 'primary' : 'tertiary'"
            size="sm"
            :aria-pressed="r.date === model"
            @click="choisir(r.date)"
          />
        </div>
        <div class="calendrier__tete">
          <CspButton
            icon="ri:arrow-left-s-line"
            variant="tertiary-no-outline"
            size="sm"
            aria-label="Mois précédent"
            @click="changerMois(-1)"
          />
          <span
            class="calendrier__mois"
            aria-live="polite"
          >{{ titreMois }}</span>
          <CspButton
            icon="ri:arrow-right-s-line"
            variant="tertiary-no-outline"
            size="sm"
            aria-label="Mois suivant"
            @click="changerMois(1)"
          />
        </div>
        <div class="calendrier__grille">
          <span
            v-for="(j, i) in JOURS"
            :key="`e${i}`"
            class="calendrier__jour-sem"
            aria-hidden="true"
          >{{ j }}</span>
          <template
            v-for="(c, i) in cases"
            :key="i"
          >
            <span v-if="!c" />
            <button
              v-else
              type="button"
              class="calendrier__jour"
              :class="{ 'calendrier__jour--choisi': c.date === model, 'calendrier__jour--auj': c.date === aujourdhui() }"
              :aria-label="longue(c.date)"
              :aria-pressed="c.date === model"
              @click="choisir(c.date)"
            >
              {{ c.j }}
            </button>
          </template>
        </div>
        <button
          v-if="!props.raccourcis?.length"
          type="button"
          class="calendrier__auj"
          @click="choisir(aujourdhui())"
        >
          Aujourd'hui
        </button>
      </div>
    </CspPopover>
  </div>
</template>

<style scoped lang="scss">
.champ-date {
  display: flex;
  align-items: flex-end;
  gap: var(--csp-space-2);
}

.champ-date__saisie {
  flex: 1;
  min-width: 0;
}

// Même hauteur que le champ de saisie (35 px).
.champ-date__bouton {
  flex-shrink: 0;
  justify-content: center;
  width: 2.1875rem;
  height: 2.1875rem;
  padding: 0;
}

.calendrier {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  width: 16rem;
}

.calendrier__raccourcis {
  display: flex;
  gap: var(--csp-space-2);
  padding-bottom: var(--csp-space-2);
  border-bottom: 1px solid var(--border-default-grey);

  > * {
    flex: 1;
    justify-content: center;
  }
}

.calendrier__tete {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.calendrier__mois {
  font-weight: 700;
  text-transform: capitalize;
}

.calendrier__grille {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 2px;
  text-align: center;
}

.calendrier__jour-sem {
  padding: var(--csp-space-1) 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.calendrier__jour {
  height: 2rem;
  border: 0;
  border-radius: 0.25rem;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-grey);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 1px;
  }

  &--auj {
    box-shadow: inset 0 0 0 1px var(--border-default-grey);
    font-weight: 700;
  }

  &--choisi,
  &--choisi:hover {
    background: var(--background-action-high-blue-france);
    color: var(--text-inverted-blue-france);
    font-weight: 700;
  }
}

.calendrier__auj {
  align-self: flex-start;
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
