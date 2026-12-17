<script setup lang="ts">
import type { GroupeOffre, PartieOffre } from './etapes'
import type { StepperVariant } from './nav'
import type { Offre } from './store'
import { computed, inject, ref, useId } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { aCorrigerDans, avancementEtape, champsObligatoires } from './aide'
import { etapesDe, GROUPES } from './etapes'
import { NAV_ALLEGEE, STEPPER_VARIANT } from './nav'
import TexteEtoile from './TexteEtoile.vue'

const props = withDefaults(defineProps<{
  offre: Offre
  active?: PartieOffre
  groupe?: GroupeOffre
  seule?: GroupeOffre
  apercu?: { n: number, actif: boolean }
  variant?: StepperVariant
  compact?: boolean
  showNumbers?: boolean
}>(), {
  variant: undefined,
  compact: undefined,
  showNumbers: true,
})
const emit = defineEmits<{ choisir: [id: PartieOffre, n: number], apercu: [] }>()

const injectedVariant = inject(STEPPER_VARIANT, undefined)
const injectedCompact = inject(NAV_ALLEGEE, false)
const resolvedVariant = computed<StepperVariant>(() => {
  if (props.variant) {
    return props.variant
  }
  if (props.compact !== undefined) {
    return props.compact ? (props.showNumbers ? 'compact-numbered' : 'compact-unnumbered') : 'detailed'
  }
  if (injectedVariant) {
    return injectedVariant.value
  }
  return injectedCompact ? 'compact-numbered' : 'detailed'
})
const isCompact = computed(() => resolvedVariant.value !== 'detailed')
const isAlice2Ter = computed(() => resolvedVariant.value === 'alice-2ter')
const isStacked = computed(() => resolvedVariant.value === 'compact-stacked')
const showStepNumbers = computed(() => resolvedVariant.value !== 'compact-unnumbered')

const champs = computed(() => champsObligatoires(props.offre))
function etat(id: string) {
  const c = champs.value.filter(x => x.partie === id)
  return { total: c.length, reste: c.filter(x => !x.ok).length, invalides: c.filter(x => x.invalide).length }
}
const groupes = computed(() => GROUPES.map((g, gi) => ({
  ...g,
  n: gi + 1,
  etapes: etapesDe(props.offre).map((e, i) => ({ ...e, n: i + 1, ...etat(e.id) })).filter(e => e.groupe === g.id),
})).filter(g => !props.seule || g.id === props.seule))

const listId = useId()
const open = ref(false)
function choose(id: PartieOffre, n: number) {
  open.value = false
  emit('choisir', id, n)
}
function chooseApercu() {
  open.value = false
  emit('apercu')
}
</script>

<template>
  <nav
    class="etapes"
    :class="{
      'etapes--allegee': isCompact,
      'etapes--dsfr': isCompact && !isAlice2Ter,
      'etapes--dsfr-stacked': isStacked,
      'etapes--2ter': isAlice2Ter,
      'etapes--detailed': !isCompact,
    }"
    aria-label="Étapes du formulaire"
  >
    <button
      type="button"
      class="etapes__resume"
      :aria-expanded="open"
      :aria-controls="listId"
      @click="open = !open"
    >
      <span>{{ seule ? 'Parties de l\'annonce' : 'Étapes de l\'offre' }}</span>
      <CspIcon
        :name="open ? 'ri:arrow-up-s-line' : 'ri:arrow-down-s-line'"
        :size="16"
      />
    </button>
    <div
      :id="listId"
      class="etapes__liste"
      :class="{ 'etapes__liste--repliee': !open }"
    >
      <div
        v-for="g in groupes"
        :key="g.id"
        class="partie"
        :class="{ 'partie--active': g.id === groupe }"
      >
        <p
          v-if="!seule"
          class="partie__titre"
        >
          {{ g.titre }}
        </p>
        <ol>
          <li
            v-for="e in g.etapes"
            :key="e.id"
          >
            <button
              type="button"
              class="etape"
              :class="{ 'etape--active': active === e.id }"
              :aria-current="active === e.id ? 'step' : undefined"
              @click="choose(e.id, e.n)"
            >
              <template v-if="isAlice2Ter">
                <span
                  v-if="!seule"
                  class="etape__num"
                  aria-hidden="true"
                >{{ e.n }}</span>
                <span class="etape__titre">{{ e.titre }}</span>
                <span
                  v-if="e.total"
                  class="sr-only"
                >, {{ avancementEtape(e.total, e.reste, e.invalides) }}</span>
                <CspIcon
                  v-if="e.invalides"
                  class="etape__etat etape__etat--erreur"
                  name="ri:error-warning-fill"
                  :size="16"
                />
                <CspIcon
                  v-else-if="e.total && !e.reste"
                  class="etape__etat etape__etat--ok"
                  name="ri:checkbox-circle-fill"
                  :size="16"
                />
                <span
                  v-else-if="e.reste"
                  class="etape__pastille"
                  aria-hidden="true"
                  :title="`${e.reste} champ${e.reste > 1 ? 's' : ''} obligatoire${e.reste > 1 ? 's' : ''} à remplir`"
                >{{ e.reste }}</span>
              </template>
              <template v-else-if="isStacked">
                <span
                  v-if="!seule"
                  class="etape__num"
                  aria-hidden="true"
                >{{ e.n }}.</span>
                <span class="etape__corps">
                  <span class="etape__titre">{{ e.titre }}</span>
                  <span
                    v-if="e.total && e.reste"
                    class="etape__reste"
                    :class="{ 'etape__reste--erreur': e.invalides }"
                  >
                    <CspIcon
                      v-if="e.invalides"
                      name="ri:error-warning-fill"
                      :size="14"
                    />
                    <TexteEtoile :texte="aCorrigerDans(offre, e.id) || avancementEtape(e.total, e.reste, e.invalides)" />
                  </span>
                  <span
                    v-else-if="e.total"
                    class="sr-only"
                  >, {{ avancementEtape(e.total, e.reste) }}</span>
                </span>
                <CspIcon
                  v-if="e.total && !e.reste"
                  class="etape__etat etape__etat--ok"
                  name="ri:checkbox-circle-fill"
                  :size="16"
                />
              </template>
              <template v-else-if="isCompact">
                <span
                  v-if="!seule && showStepNumbers"
                  class="etape__num"
                  aria-hidden="true"
                >{{ e.n }}.</span>
                <span class="etape__titre">{{ e.titre }}</span>
                <span
                  v-if="e.total"
                  class="sr-only"
                >, {{ avancementEtape(e.total, e.reste, e.invalides) }}</span>
                <span
                  v-if="e.invalides"
                  class="etape__compte etape__compte--error"
                  aria-hidden="true"
                >
                  <CspIcon
                    name="ri:error-warning-fill"
                    :size="14"
                  />
                  {{ e.invalides }} à corriger
                </span>
                <CspIcon
                  v-else-if="e.total && !e.reste"
                  class="etape__etat etape__etat--ok"
                  name="ri:checkbox-circle-fill"
                  :size="16"
                />
                <span
                  v-else-if="e.reste"
                  class="etape__compte"
                  aria-hidden="true"
                  :title="`${e.reste} champ${e.reste > 1 ? 's' : ''} obligatoire${e.reste > 1 ? 's' : ''} à remplir`"
                >{{ e.reste }} à remplir</span>
              </template>
              <template v-else>
                <span class="etape__num">{{ e.n }}</span>
                <span class="etape__corps">
                  <span class="etape__titre">{{ e.titre }}</span>
                  <span
                    v-if="e.total"
                    class="etape__reste"
                    :class="{ 'etape__reste--ok': !e.reste, 'etape__reste--erreur': e.invalides }"
                  >
                    <CspIcon
                      v-if="!e.reste"
                      name="ri:checkbox-circle-fill"
                      :size="14"
                    />
                    <CspIcon
                      v-else-if="e.invalides"
                      name="ri:error-warning-fill"
                      :size="14"
                    />
                    <span
                      v-if="!e.reste"
                      class="sr-only"
                    >{{ avancementEtape(e.total, e.reste) }}</span>
                    <TexteEtoile
                      v-else
                      :texte="aCorrigerDans(offre, e.id) || avancementEtape(e.total, e.reste, e.invalides)"
                    />
                  </span>
                </span>
              </template>
            </button>
          </li>
        </ol>
      </div>
      <div
        v-if="apercu"
        class="partie partie--fin"
        :class="{ 'partie--active': apercu.actif }"
      >
        <p
          v-if="!isCompact"
          class="partie__titre"
        >
          Vérification avant publication
        </p>
        <ol>
          <li>
            <button
              type="button"
              class="etape"
              :class="{ 'etape--active': apercu.actif }"
              :aria-current="apercu.actif ? 'step' : undefined"
              @click="chooseApercu"
            >
              <span
                v-if="!isCompact || isAlice2Ter"
                class="etape__num"
              >{{ apercu.n }}</span>
              <span
                v-if="isCompact"
                class="etape__titre"
              >Aperçu et publication</span>
              <span
                v-else
                class="etape__corps"
              >
                <span class="etape__titre">Aperçu et publication</span>
                <span class="etape__reste">Relire l'offre avant de la publier</span>
              </span>
            </button>
          </li>
        </ol>
      </div>
    </div>
  </nav>
</template>

<style scoped lang="scss">
.etapes {
  position: sticky;
  top: var(--csp-space-4);

  @media (width <= 64rem) {
    position: static;
  }
}

.etapes__liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);

  @media (width <= 64rem) {
    &--repliee {
      display: none;
    }

    &:not(&--repliee) {
      margin-top: var(--csp-space-4);
    }
  }
}

.etapes__resume {
  display: none;

  @media (width <= 64rem) {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: var(--csp-space-2);
    width: 100%;
    padding: var(--csp-space-3) 0;
    border: 0;
    border-block: 1px solid var(--border-default-grey);
    background: none;
    font: inherit;
    font-size: var(--csp-font-size-base);
    font-weight: var(--csp-font-weight-bold);
    color: var(--text-title-grey);
    text-align: left;
    cursor: pointer;

    &:focus-visible {
      outline: 2px solid var(--csp-focus-ring-color);
      outline-offset: 2px;
    }
  }
}

.partie {
  ol {
    display: flex;
    flex-direction: column;
    gap: 2px;
    margin: var(--csp-space-2) 0 0;
    padding: 0;
    list-style: none;
  }

  ol:first-child {
    margin-top: 0;
  }
}

.partie__titre {
  margin: 0;
  font-weight: 700;
  font-size: var(--csp-font-size-sm);
  line-height: 1.3;
  color: var(--text-title-grey);
}

.etape {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  width: 100%;
  padding: var(--csp-space-2);
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-grey);
  text-align: left;
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.etape--active {
  background: var(--background-alt-blue-france);
  font-weight: 700;
  color: var(--text-action-high-blue-france);
}

.etape__num {
  flex-shrink: 0;
  align-self: flex-start;
  min-width: 1.125rem;
  font-weight: var(--csp-font-weight-regular);
  font-variant-numeric: tabular-nums;
  color: var(--text-mention-grey);
}

.etape--active .etape__num {
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
}

.etape__corps {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.etape__reste {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-weight: 400;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);

  &--ok {
    color: var(--text-default-success);
  }

  &--erreur {
    color: var(--text-default-error);
  }
}

.etapes--allegee {
  .etapes__liste {
    gap: var(--csp-space-4);
  }

  .partie ol {
    gap: 0;
    margin-top: var(--csp-space-1);
  }

  .partie ol:first-child {
    margin-top: 0;
  }

  .etape__titre {
    flex: 1;
    min-width: 0;
  }

  .partie--fin {
    padding-top: var(--csp-space-3);
    border-top: 1px solid var(--border-default-grey);
  }
}

.etapes--dsfr {
  .partie__titre {
    padding-inline: var(--csp-space-3);
  }

  .etape {
    position: relative;
    align-items: baseline;
    padding: 6px var(--csp-space-2) 6px var(--csp-space-3);
  }

  .etape--active {
    background: none;
    color: var(--text-active-blue-france);

    .etape__num {
      color: var(--text-active-blue-france);
    }

    &::before {
      content: '';
      position: absolute;
      inset-block: var(--csp-space-2);
      left: 0;
      width: 2px;
      background: var(--border-active-blue-france);
    }

    &:hover {
      background: var(--background-default-grey-hover);
    }
  }
}

.etapes--dsfr-stacked {
  .etape {
    align-items: flex-start;
    padding: var(--csp-space-2) var(--csp-space-2) var(--csp-space-2) var(--csp-space-3);
  }

  .etape__corps {
    gap: 2px;
  }

  .etape__reste {
    line-height: 1.35;

    :deep(svg) {
      flex-shrink: 0;
    }
  }

  .etape__etat {
    align-self: flex-start;
    margin-top: 2px;
  }
}

.etapes--2ter {
  .partie ol {
    position: relative;
    margin-top: var(--csp-space-2);
    padding-left: var(--csp-space-3);

    &::before {
      content: '';
      position: absolute;
      inset-block: 0;
      left: 0;
      width: 2px;
      background: var(--border-default-grey);
    }
  }

  .partie--active ol::before {
    background: var(--border-plain-blue-france);
  }

  .etape {
    padding: 6px var(--csp-space-2);
  }

  .etape__num {
    align-self: center;
    min-width: 1.125rem;
  }
}

.etapes--detailed {
  .partie ol {
    position: relative;
    padding-left: var(--csp-space-3);

    &::before {
      content: '';
      position: absolute;
      inset-block: 0;
      left: 0;
      width: 2px;
      background: var(--border-default-grey);
    }
  }

  .partie--active ol::before {
    background: var(--border-plain-blue-france);
  }

  .etape__num {
    display: inline-grid;
    place-items: center;
    width: 1.5rem;
    height: 1.5rem;
    border-radius: 50%;
    background: var(--background-contrast-grey);
    font-size: var(--csp-font-size-xs);
    font-weight: 700;
    color: var(--text-default-grey);
  }

  .etape--active .etape__num {
    background: var(--background-action-high-blue-france);
    color: var(--text-inverted-blue-france);
  }
}

.etape__etat {
  flex-shrink: 0;
  align-self: center;

  &--ok {
    color: var(--text-default-success);
  }

  &--erreur {
    color: var(--text-default-error);
  }
}

.etape__pastille {
  flex-shrink: 0;
  min-width: 1.25rem;
  padding: 0 var(--csp-space-1);
  border-radius: 1rem;
  background: var(--background-contrast-grey);
  font-size: var(--csp-font-size-xs);
  font-weight: 700;
  line-height: 1.25rem;
  font-variant-numeric: tabular-nums;
  text-align: center;
  color: var(--text-default-grey);
}

.etape__compte {
  flex-shrink: 0;
  font-size: var(--csp-font-size-xs);
  font-weight: var(--csp-font-weight-regular);
  font-variant-numeric: tabular-nums;
  color: var(--text-mention-grey);

  &--error {
    display: inline-flex;
    align-items: center;
    gap: var(--csp-space-1);
    font-weight: var(--csp-font-weight-medium);
    color: var(--text-default-error);

    :deep(svg) {
      align-self: center;
    }
  }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}
</style>
