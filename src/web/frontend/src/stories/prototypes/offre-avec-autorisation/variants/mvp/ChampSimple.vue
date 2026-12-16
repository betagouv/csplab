<script setup lang="ts">
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspTooltip from '@/components/base/CspTooltip/CspTooltip.vue'
import { MESSAGE_OBLIGATOIRE, useCorrection, useManquants, useVerrous } from './aide'
import Compteur from './Compteur.vue'
import MarqueSocle from './MarqueSocle.vue'

// Structure de champ DSFR pour les composants partagés qui ne l'offrent pas entièrement :
// libellé, texte d'aide gris sous le libellé (ex. « Champ obligatoire »), le champ, puis un message
// d'information sous le champ (icône bleue). Le composant glissé dedans garde son libellé, masqué à l'écran
// quand ce cadre affiche le sien.
// Erreur « Ce champ est obligatoire. » (Alice, 10/12/2026) : d'après les champs manquants du parcours, repérés par le
// libellé ou par `cle` ; `manquant` force l'état (ex. le niveau d'une langue précise).
const props = withDefaults(defineProps<{ label?: string, hint?: string, forId?: string, info?: string, obligatoire?: boolean, bulle?: string, cle?: string, manquant?: boolean, compteur?: { texte?: string, max: number }, erreur?: string }>(), { manquant: undefined, erreur: undefined })
const manquants = useManquants()
const verrous = useVerrous()
// Pendant l'attente d'autorisation, les champs examinés par les valideurs sont désactivés (Alice, 16/12/2026).
const verrouille = computed(() => verrous.value.has(props.label ?? ''))
// `erreur` : message propre au champ (ex. lien mal formé), affiché comme l'erreur « obligatoire » (harmonisation, 10/12/2026).
const correction = useCorrection()
// Champ visé par une correction du valideur : en erreur, avec qui la demande (Alice, 11/12/2026).
const aCorriger = computed(() => correction.value.get(props.label ?? ''))
const enErreur = computed(() => Boolean(props.erreur) || Boolean(aCorriger.value) || (props.manquant ?? (props.obligatoire && manquants.value.has(props.cle ?? props.label ?? ''))))
</script>

<template>
  <div
    class="champ"
    :class="{ 'champ--manquant': enErreur }"
  >
    <component
      :is="forId ? 'label' : 'p'"
      v-if="label"
      :for="forId"
      class="champ__label"
    >
      <span class="champ__ligne">{{ label }}<abbr
        v-if="obligatoire"
        class="champ__etoile"
        title="obligatoire"
      > *</abbr><MarqueSocle :label="label" /><CspTooltip
        v-if="bulle"
        :content="bulle"
        side="top"
      ><span
        class="champ__bulle"
        tabindex="0"
        :aria-label="bulle"
      ><CspIcon
        name="ri:information-line"
        :size="16"
      /></span></CspTooltip></span>
      <span
        v-if="hint"
        class="champ__hint"
      >{{ hint }}</span>
    </component>
    <fieldset
      class="champ__saisie"
      :class="{ champ__controle: label }"
      :disabled="verrouille"
    >
      <slot />
    </fieldset>
    <!-- Erreur ou information à gauche, compteur à droite, sur la même ligne (Alice, 10/12/2026) -->
    <div
      v-if="enErreur || info || compteur"
      class="champ__pied"
    >
      <div class="champ__messages">
        <p
          v-if="enErreur"
          class="champ__erreur"
        >
          <CspIcon
            name="ri:error-warning-fill"
            :size="16"
          />
          {{ erreur ?? aCorriger ?? MESSAGE_OBLIGATOIRE }}
        </p>
        <p
          v-if="info"
          class="champ__info"
        >
          <CspIcon
            name="ri:information-fill"
            :size="16"
          />
          {{ info }}
        </p>
      </div>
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
.champ__saisie {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.champ__label {
  display: flex;
  flex-direction: column;
  gap: var(--csp-field-hint-gap, 0.25rem);
  margin: 0 0 var(--csp-field-label-gap, 0.5rem);
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-default-grey);
}

.champ__hint {
  font-size: 0.75rem;
  font-weight: 400;
  color: var(--text-mention-grey);
}

.champ--manquant {
  scroll-margin-top: var(--csp-space-8);
  padding-left: var(--csp-space-3);
  box-shadow: inset 2px 0 0 var(--border-plain-error);

  > .champ__label {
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

.champ__pied {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-4);
}

.champ__messages {
  flex: 1;
  min-width: 0;
}

.champ__compteur {
  flex-shrink: 0;
  margin: var(--csp-space-2) 0 0 auto;
}

.champ__erreur {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-1);
  margin: var(--csp-space-2) 0 0;
  font-size: 0.75rem;
  color: var(--text-default-error);

  :deep(svg) {
    flex-shrink: 0;
  }
}

.champ__info {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-1);
  margin: var(--csp-space-2) 0 0;
  font-size: 0.75rem;
  color: var(--text-default-info);

  :deep(svg) {
    flex-shrink: 0;
  }
}

.champ__controle :deep(.csp-textarea-group__label),
.champ__controle :deep(.csp-input-group__label),
.champ__controle :deep(.csp-select-group__label),
.champ__controle :deep(.csp-combobox__label),
.champ__controle :deep(legend) {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}
.champ__bulle {
  display: inline-flex;
  vertical-align: middle;
  margin-left: var(--csp-space-1);
  color: var(--text-mention-grey);
  cursor: help;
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

  .champ__etoile {
    margin-left: 0.25em;
  }
}
</style>
