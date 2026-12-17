<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed, nextTick, provide, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { aCorrigerDans, avancementEtape, champsObligatoires, champsSocle, champsVerrouilles, CLE_CORRECTION, CLE_MANQUANTS, CLE_VERROUS, messagesCorrection } from './aide'
import { ETAPES_OFFRE } from './etapes'
import FormCandidature from './FormCandidature.vue'
import FormDiffusion from './FormDiffusion.vue'
import FormEtape from './FormEtape.vue'
import FormPublication from './FormPublication.vue'
import { resume } from './resume'
import { db } from './store'
import TexteEtoile from './TexteEtoile.vue'
import TexteRiche from './TexteRiche.vue'

// Un bloc de la page de l'offre (façon Malt, retour Alice du 25/11/2026) : l'étape en lecture, et un crayon pour
// la modifier sur place. On modifie une copie : « Annuler » ne change rien, « Enregistrer » applique.
const props = defineProps<{ offre: Offre, partie: PartieOffre, modifiable: boolean, verrouille?: string, framed?: boolean }>()
const emit = defineEmits<{ enregistre: [titre: string, champs: string[]], renvoyer: [] }>()
const edition = defineModel<boolean>('edition', { default: false })
const etape = computed(() => ETAPES_OFFRE.find(e => e.id === props.partie)!)
const lignes = computed(() => resume(props.offre, props.partie))
// Lecture plus aérée (Alice, 30/11/2026) : les champs remplis (et ceux à renseigner) un par un ; les champs facultatifs
// vides regroupés sur une ligne en bas du bloc.
const remplies = computed(() => lignes.value.filter(l => l.valeur || l.liste?.length || l.groups?.length || l.manque))
const vides = computed(() => lignes.value.filter(l => !remplies.value.includes(l)).map(l => l.label))
const champs = computed(() => champsObligatoires(props.offre).filter(c => c.partie === props.partie))
const total = computed(() => champs.value.length)
const reste = computed(() => champs.value.filter(c => !c.ok).length)

const copie = ref<Offre | null>(null)
const refuse = ref(false)
const aCorriger = computed(() => (copie.value && props.partie === 'mode' && props.offre.etat !== 'brouillon' ? champsObligatoires(copie.value).filter(c => c.partie === 'mode' && !c.ok) : []))
provide(CLE_MANQUANTS, computed(() => new Set(refuse.value ? aCorriger.value.map(c => c.label) : [])))
const suivie = computed(() => copie.value ?? props.offre)
const messages = computed(() => messagesCorrection(suivie.value))
provide(CLE_CORRECTION, messages)
provide(CLE_VERROUS, computed(() => champsVerrouilles(props.offre)))
const enCorrection = computed(() => db.organisme.validationActive && Boolean(props.offre.correction) && props.offre.validationEtat === 'non_demandee')
const renvoiPossible = computed(() => champsSocle(suivie.value).every(c => c.ok))
async function enregistrerEtRenvoyer() {
  await enregistrer()
  emit('renvoyer')
}
watch(edition, (v) => {
  refuse.value = false
  copie.value = v ? JSON.parse(JSON.stringify(props.offre)) as Offre : null
}, { immediate: true })

// Les champs changés sont notés dans l'historique d'activité (revue UI, 27/11/2026).
async function enregistrer() {
  if (aCorriger.value.length) {
    refuse.value = true
    await nextTick()
    document.querySelector<HTMLElement>('.bloc--edition .champ--manquant input')?.focus()
    return
  }
  const cible = props.offre
  const avant = resume(cible, props.partie)
  Object.assign(cible, JSON.parse(JSON.stringify(copie.value)))
  const apres = resume(cible, props.partie)
  const changes = apres.filter(l => JSON.stringify(l) !== JSON.stringify(avant.find(a => a.label === l.label))).map(l => l.label)
  edition.value = false
  emit('enregistre', etape.value.titre, changes)
}
</script>

<template>
  <section
    :id="`bloc-${partie}`"
    class="bloc"
    :class="{ 'bloc--edition': edition, 'bloc--framed': framed }"
  >
    <header class="bloc__tete">
      <h3 class="bloc__titre">
        {{ etape.titre }}
      </h3>
      <span
        v-if="reste"
        class="bloc__reste"
      >
        <CspIcon
          name="ri:error-warning-line"
          :size="16"
        />
        <TexteEtoile :texte="aCorrigerDans(offre, partie) || avancementEtape(total, reste, champs.filter(c => c.invalide).length)" />
      </span>
      <span class="bloc__espace" />
      <span
        v-if="verrouille"
        class="bloc__verrou"
      >
        <CspIcon
          name="ri:lock-line"
          :size="16"
        />
        {{ verrouille }}
      </span>
      <CspButton
        v-else-if="modifiable && !edition"
        label="Modifier"
        variant="tertiary-no-outline"
        size="sm"
        :aria-label="`Modifier : ${etape.titre}`"
        @click="edition = true"
      />
    </header>

    <template v-if="edition && copie">
      <FormEtape
        :offre="copie"
        :partie="partie"
      />
      <div
        class="bloc__actions"
        :class="{ 'bloc__actions--collees': enCorrection }"
      >
        <!-- Offre en ligne : prévenir à côté des boutons, au moment de modifier (Alice, 26/11/2026) -->
        <p
          v-if="offre.etat === 'publiee'"
          class="bloc__en-ligne"
        >
          <CspIcon
            name="ri:information-line"
            :size="16"
          />
          Offre en ligne : les modifications seront visibles tout de suite par les candidats.
        </p>
        <p
          v-if="enCorrection && !renvoiPossible"
          class="bloc__a-corriger"
        >
          Renvoi possible une fois corrigé : {{ champsSocle(suivie).filter(c => !c.ok).map(c => c.label).join(', ').toLowerCase() }}.
        </p>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="edition = false"
        />
        <!-- Multidiffusion d'une offre en ligne : le bouton publie sur les sites cochés (Alice, 30/11/2026) -->
        <CspButton
          :label="partie === 'diffusion' && offre.etat === 'publiee' ? 'Publier' : 'Enregistrer'"
          :icon="partie === 'diffusion' && offre.etat === 'publiee' ? 'ri:send-plane-line' : undefined"
          :variant="enCorrection ? 'secondary' : 'primary'"
          is-icon-left
          @click="enregistrer"
        />
        <CspButton
          v-if="enCorrection"
          label="Enregistrer et renvoyer la demande"
          icon="ri:send-plane-line"
          is-icon-left
          :disabled="!renvoiPossible"
          @click="enregistrerEtRenvoyer"
        />
      </div>
    </template>

    <FormPublication
      v-else-if="partie === 'publication'"
      :offre="offre"
      lecture
    />
    <!-- Multidiffusion : les mêmes cartes que dans le formulaire, avec l'état de publication (Alice, 27/11/2026) -->
    <FormDiffusion
      v-else-if="partie === 'diffusion'"
      :offre="offre"
      lecture
    />
    <!-- Formulaire de candidature : les mêmes lignes qu'en modification, le choix mis en évidence (Alice, 30/11/2026) -->
    <FormCandidature
      v-else-if="partie === 'formulaire' || partie === 'documents'"
      :offre="offre"
      :partie="partie"
      lecture
    />
    <dl
      v-else
      class="lecture"
    >
      <div
        v-for="l in remplies"
        :key="l.label"
        class="lecture__ligne"
        :class="{ 'lecture__ligne--long': l.long || l.liste || l.groups }"
      >
        <dt>{{ l.label }}</dt>
        <dd
          v-if="l.groups && l.groups.length"
          class="skill-groups"
        >
          <div
            v-for="group in l.groups"
            :key="group.title"
            class="skill-groups__column"
          >
            <p class="skill-groups__title">
              {{ group.title }}
            </p>
            <ul class="skill-groups__list">
              <li
                v-for="item in group.items"
                :key="item"
              >
                {{ item }}
              </li>
            </ul>
          </div>
        </dd>
        <dd v-else-if="l.liste && l.liste.length">
          <ul class="puces">
            <li
              v-for="x in l.liste"
              :key="x"
            >
              {{ x }}
            </li>
          </ul>
        </dd>
        <!-- Champs longs : avec leur mise en forme (éditeur de texte, Alice, 10/12/2026) -->
        <dd
          v-else-if="l.valeur && l.long"
          class="lecture__valeur lecture__valeur--riche"
        >
          <TexteRiche :texte="l.valeur" />
        </dd>
        <dd
          v-else-if="l.valeur"
          class="lecture__valeur"
        >
          {{ l.valeur }}
        </dd>
        <dd
          v-else-if="l.manque"
          class="lecture__manque"
        >
          À renseigner
        </dd>
        <dd
          v-else
          class="lecture__vide"
        >
          Non renseigné
        </dd>
        <dd
          v-if="messages.has(l.label)"
          class="lecture__corriger"
        >
          {{ messages.get(l.label) }}
        </dd>
      </div>
    </dl>
    <p
      v-if="!edition && !['publication', 'diffusion', 'formulaire', 'documents'].includes(partie) && vides.length"
      class="lecture__vides"
    >
      <span class="lecture__vides-label">Non renseignés :</span> {{ vides.join(', ') }}
    </p>
  </section>
</template>

<style scoped lang="scss">
.bloc {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  scroll-margin-top: var(--csp-space-16, 4rem);

  & + & {
    padding-top: var(--csp-space-8);
    border-top: 1px solid var(--border-default-grey);
  }

  &--framed {
    padding: var(--csp-space-6);
    border: 1px solid var(--border-default-grey);
    background: var(--background-default-grey);

    & + & {
      padding-top: var(--csp-space-6);
    }
  }

  &--edition {
    margin-inline: calc(-1 * var(--csp-space-4));
    padding: var(--csp-space-6) var(--csp-space-4);
    background: var(--background-alt-grey);
  }
}

.bloc__tete {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-3);
}

.bloc__titre {
  margin: 0;
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.3;
  color: var(--text-title-grey);
}

.bloc__reste,
.bloc__verrou {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-space-1);
  font-size: var(--csp-font-size-sm);
}

.bloc__reste {
  color: var(--text-default-warning);
}

.bloc__verrou {
  color: var(--text-mention-grey);
}

.bloc__espace {
  flex: 1;
}

.bloc__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: var(--csp-space-3);
  padding-top: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
}

.bloc__actions--collees {
  position: sticky;
  bottom: 0;
  z-index: 1;
  margin-bottom: calc(-1 * var(--csp-space-6) + 2px);
  padding-bottom: var(--csp-space-5);
  background: var(--background-default-grey);
}

.bloc__a-corriger {
  margin: 0 auto 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.bloc__en-ligne {
  display: flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin: 0 auto 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-info);
}

.lecture {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--csp-space-5) var(--csp-space-8);
  margin: 0;

  @media (width <= 48rem) {
    grid-template-columns: minmax(0, 1fr);
  }
}

.lecture__ligne {
  min-width: 0;

  &--long {
    grid-column: 1 / -1;
  }

  // Libellé discret, valeur lisible : on lit d'abord le contenu (Alice, 30/11/2026).
  dt {
    font-size: var(--csp-font-size-xs);
    color: var(--text-mention-grey);
  }

  dd {
    margin: var(--csp-space-1) 0 0;
    font-size: var(--csp-font-size-base);
    line-height: 1.6;
    color: var(--text-title-grey);
    white-space: pre-line;
  }
}

.lecture__ligne .lecture__corriger {
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-error);
}

.lecture__vides {
  margin: 0;
  padding-top: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.lecture__vides-label {
  font-weight: 700;
}

.lecture__vide {
  color: var(--text-mention-grey);
}

.lecture__manque {
  font-weight: 600;
  color: var(--text-default-warning);
}

.skill-groups {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--csp-space-4) var(--csp-space-8);

  @media (width <= 48rem) {
    grid-template-columns: minmax(0, 1fr);
  }
}

.skill-groups__title {
  margin: 0 0 var(--csp-space-1);
  font-size: var(--csp-font-size-xs);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-default-grey);
}

.skill-groups__list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.puces {
  columns: 18rem 2;
  column-gap: var(--csp-space-8);
  margin: 0;
  padding: 0;
  list-style: none;

  li {
    break-inside: avoid;
  }
}

.lecture__valeur--riche {
  white-space: normal;

  :deep(p),
  :deep(ul),
  :deep(ol) {
    margin: 0 0 var(--csp-space-1);
  }

  :deep(ul),
  :deep(ol) {
    padding-left: 1.5em;
  }

  :deep(ul) {
    list-style: disc;
  }

  :deep(ol) {
    list-style: decimal;
  }
}
</style>
