<script setup lang="ts">
import type { Champ } from './aide'
import type { Offre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { alerte, MESSAGE_OBLIGATOIRE, tentatives, useCorrection, useManquants, useVerrous } from './aide'
import Compteur from './Compteur.vue'
import MarqueSocle from './MarqueSocle.vue'

// Harmonisation (Alice, 10/12/2026) : même cadre que ChampSimple et que les champs du kit (libellé 14 px gras, aide
// grise sous le libellé, message sous le champ). Le conseil 💡 prend le format « information » bleu, comme les autres.
// Un champ de l'annonce avec son aide légère : un conseil 💡 qui réagit à la saisie (un seul format d'aide,
// retour Alice du 25/11/2026 : plus de « ? » à côté du libellé), une alerte au besoin, et l'indication « repris de la fiche » tant que le texte n'a pas été adapté.
// « Requis pour la validation » signale les champs déterminants pour la DAR.
const props = defineProps<{
  offre: Offre
  champ: Champ
  label?: string
  /** Texte d'aide gris sous le libellé (DSFR). */
  hint?: string
  /** Champ obligatoire pour publier : astérisque après le libellé (retour PO, F5). */
  obligatoire?: boolean
  forId?: string
  repris?: boolean
  modifie?: boolean
  /** Champ déterminant pour la demande de validation (organisme avec DAR). */
  requis?: boolean
  /** Champ validé par la DAR : verrouillé. */
  valide?: boolean
  /** Message affiché après une tentative d'envoi ou de création. */
  erreur?: string
  /** Compteur de caractères, sur la même ligne que l'aide (Alice, 10/12/2026). */
  compteur?: { texte?: string, max: number }
}>()
const emit = defineEmits<{ restaurer: [] }>()

// Champ obligatoire laissé vide à « Enregistrer et continuer » (Alice, 10/12/2026).
const manquants = useManquants()
const verrous = useVerrous()
// Pendant l'attente d'autorisation, les champs examinés par les valideurs sont désactivés (Alice, 16/12/2026).
const verrouille = computed(() => verrous.value.has(props.label ?? ''))
const correction = useCorrection()
// Champ visé par une correction du valideur (Alice, 11/12/2026).
const message = computed(() => props.erreur ?? correction.value.get(props.label ?? '') ?? (props.obligatoire && manquants.value.has(props.label ?? '') ? MESSAGE_OBLIGATOIRE : undefined))
// Les alertes « à corriger » n'apparaissent qu'après une tentative de publication (retour PO, F6).
const a = computed(() => {
  const x = alerte(props.offre, props.champ)
  return x?.niveau === 'attention' && !tentatives.has(props.offre.id) ? null : x
})
</script>

<template>
  <div
    class="champ"
    :class="{ 'champ--manquant': message }"
  >
    <div
      v-if="label"
      class="champ__tete"
    >
      <span class="champ__ligne">
        <label
          :for="forId"
          class="champ__label"
        >{{ label }}<abbr
          v-if="obligatoire"
          class="champ__etoile"
          title="obligatoire"
        > *</abbr></label>
        <MarqueSocle :label="label" />
        <span
          v-if="requis"
          class="champ__requis"
        >Requis pour la validation</span>
        <span
          v-if="valide"
          class="champ__valide"
        ><CspIcon
          name="ri:lock-line"
          :size="12"
        /> Validé · non modifiable</span>
      </span>
      <span
        v-if="repris"
        class="champ__tag"
      >Repris de la fiche</span>
      <button
        v-else-if="modifie && !verrouille"
        type="button"
        class="champ__lien"
        @click="emit('restaurer')"
      >
        Reprendre le texte de la fiche
      </button>
    </div>
    <p
      v-if="label && hint"
      class="champ__hint"
    >
      {{ hint }}
    </p>
    <div
      v-if="label"
      class="champ__espace"
    />
    <fieldset
      class="champ__saisie"
      :disabled="verrouille"
    >
      <slot />
    </fieldset>
    <!-- Aide ou erreur à gauche, compteur à droite, sur la même ligne (Alice, 10/12/2026) -->
    <div
      v-if="message || a || compteur"
      class="champ__pied"
    >
      <p
        v-if="message"
        class="champ__erreur"
        role="alert"
      >
        <CspIcon
          name="ri:error-warning-fill"
          :size="16"
        />
        {{ message }}
      </p>
      <p
        v-else-if="a"
        class="champ__alerte"
        :class="`champ__alerte--${a.niveau}`"
      >
        <CspIcon
          :name="a.niveau === 'attention' ? 'ri:error-warning-fill' : 'ri:information-fill'"
          :size="16"
        />
        {{ a.texte }}
      </p>
      <Compteur
        v-if="compteur"
        class="champ__compteur"
        :texte="compteur.texte"
        :max="compteur.max"
      />
    </div>
  </div>
</template>

<style scoped lang="scss">
.champ {
  display: flex;
  flex-direction: column;
}

.champ__saisie {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.champ__espace {
  height: var(--csp-field-label-gap, 0.5rem);
}

.champ__tete {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--csp-space-3);
}

.champ__hint {
  margin: var(--csp-field-hint-gap, 0.25rem) 0 0;
  font-size: 0.75rem;
  color: var(--text-mention-grey);
}

.champ__label {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-default-grey);
}

.champ__requis {
  margin-left: var(--csp-space-2);
  padding: 0 var(--csp-space-1);
  background: var(--background-alt-blue-france);
  font-size: var(--csp-font-size-xs);
  color: var(--text-action-high-blue-france);
  white-space: nowrap;
}

.champ__valide {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  margin-left: var(--csp-space-2);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
  white-space: nowrap;
}

.champ__pied {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-4);
  margin-top: var(--csp-space-2);

  > p {
    flex: 1;
    min-width: 0;
  }
}

.champ__compteur {
  flex-shrink: 0;
  margin: 0 0 0 auto;
}

.champ__erreur {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-1);
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-default-error);

  :deep(svg) {
    flex-shrink: 0;
  }
}

.champ--manquant {
  scroll-margin-top: var(--csp-space-8);
  padding-left: var(--csp-space-3);
  box-shadow: inset 2px 0 0 var(--border-plain-error);

  .champ__label {
    color: var(--text-default-error);
  }

  :deep(.csp-input) {
    --csp-input-border: var(--border-plain-error);
  }

  :deep(.csp-textarea) {
    --csp-textarea-border: var(--border-plain-error);
  }

  :deep(.csp-select) {
    box-shadow: inset 0 0 0 1px var(--border-plain-error);
  }
}

.champ__tag {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.champ__alerte {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-1);
  margin: 0;
  font-size: 0.75rem;
  color: var(--text-default-info);

  :deep(svg) {
    flex-shrink: 0;
  }

  &--attention {
    color: var(--text-default-warning);
  }
}

.champ__lien {
  margin-left: var(--csp-space-1);
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-xs);
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}
.champ__etoile {
  color: var(--text-default-error);
  text-decoration: none;
}

// La mention « Pour l'autorisation » reste à droite du libellé, sur la même ligne (Alice, 11/12/2026). Le libellé ne
// passe pas à la ligne même dans un champ étroit (nombre de postes au tiers) : il déborde sur la largeur libre du bloc.
.champ__ligne {
  display: flex;
  flex-wrap: nowrap;
  align-items: center;
  width: max-content;
  white-space: nowrap;

  :deep(.socle) {
    flex-shrink: 0;
  }
}
</style>
