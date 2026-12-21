<script setup lang="ts">
import type { AuthorizationMark, SaveLabelsMode } from './nav'
import type { Offre } from './store'
import { computed, inject, nextTick, provide, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { avancementEtape, champsObligatoires, champsVerrouilles, CLE_CORRECTION, CLE_MANQUANTS, CLE_VERROUS, etapesControlees, messagesCorrection } from './aide'
import { etapesDe, placementSocle } from './etapes'
import FormEtape from './FormEtape.vue'
import { AUTHORIZATION_MARK, NAV_ALLEGEE, SAVE_LABELS } from './nav'
import NavEtapes from './NavEtapes.vue'
import { AUTHORIZATION_FIELDS } from './store'
import { socleComplet } from './suivi'
import TexteEtoile from './TexteEtoile.vue'

// Formulaire de création, une page par étape (retour Alice du 25/11/2026). À gauche, les étapes regroupées dans les
// deux grandes parties : « Annonce visible du candidat » et « Formulaire de candidature » (et « Diffusion »). Les étapes restent
// cliquables : on n'est jamais bloqué. Une étape est cochée quand ses champs obligatoires sont remplis.
// `lectureSeule` : offre en attente d'autorisation (pour qui n'est pas valideur) ou refusée : tout est désactivé.
const props = defineProps<{ offre: Offre, lectureSeule?: boolean }>()
const emit = defineEmits<{ demander: [] }>()
const etape = defineModel<number>('etape', { default: 1 })
const surPlace = placementSocle.valeur === 'sur_place'
const authorizationMark = inject(AUTHORIZATION_MARK, ref<AuthorizationMark>('mention'))
const saveLabels = inject(SAVE_LABELS, ref<SaveLabelsMode>('explicit-save'))
const nextActionLabel = computed(() => (saveLabels.value === 'autosave' ? 'Continuer' : 'Enregistrer et continuer'))

// Dernière étape « Aperçu et publication » (Alice, 10/12/2026) : après la dernière étape du formulaire, dans la même
// page, avec les boutons au même endroit (« Précédent » à gauche, l'action principale à droite). Elle ne fait pas
// partie des étapes de l'offre (page de l'offre, récapitulatif, champs obligatoires) : seulement du parcours.
const FALLBACK_STEP = { id: 'poste' as const, groupe: 'annonce' as const, titre: 'Le poste', aide: '' }
const etapes = computed(() => etapesDe(props.offre))
const apercu = computed(() => etapes.value.length + 1)
const surApercu = computed(() => etape.value === apercu.value)
const courante = computed(() => etapes.value[Math.min(etape.value, etapes.value.length) - 1] ?? FALLBACK_STEP)
const derniere = surApercu
// Variante 2 : depuis la première étape, on peut demander l'autorisation dès que le socle est rempli.
const demandePossible = computed(() => !surPlace && courante.value.id === 'demande' && props.offre.validationEtat === 'non_demandee' && socleComplet(props.offre))
const titreSuivante = computed(() => etapes.value[etape.value]?.titre ?? 'Aperçu et publication')
watch(apercu, (maxStep) => {
  if (etape.value > maxStep) {
    etape.value = maxStep
  }
})

function aller(n: number) {
  etape.value = n
  document.querySelectorAll('.ats__main, .csp-page-container').forEach(e => e.scrollTo({ top: 0 }))
}
// « Enregistrer et continuer » (Alice, 10/12/2026). Si des champs obligatoires de l'étape sont vides, une fenêtre
// propose de les afficher (en erreur, la page défile jusqu'au premier) ou de continuer quand même : on n'est jamais
// bloqué. Les étapes ainsi contrôlées gardent leurs champs vides en erreur, jusqu'à ce qu'ils soient remplis.
const cle = (partie: string) => `${props.offre.id}:${partie}`
provide(CLE_MANQUANTS, computed(() => new Set(champsObligatoires(props.offre).filter(c => !c.ok && etapesControlees.has(cle(c.partie))).map(c => c.label))))
// Correction demandée : le champ visé est en erreur jusqu'à ce qu'il soit modifié (Alice, 11/12/2026).
provide(CLE_CORRECTION, computed(() => messagesCorrection(props.offre)))
provide(CLE_VERROUS, computed(() => champsVerrouilles(props.offre)))
// Suivi allégé (test, Alice 10/12/2026) : l'avancement de l'étape, retiré de la navigation, s'affiche près du bouton.
const allegee = inject(NAV_ALLEGEE, false)
const etatEtape = computed(() => {
  const c = surApercu.value ? [] : champsObligatoires(props.offre).filter(x => x.partie === courante.value.id)
  const reste = c.filter(x => !x.ok).length
  const invalides = c.filter(x => x.invalide).length
  return { total: c.length, reste, invalides, texte: avancementEtape(c.length, reste, invalides) }
})
const obligatoires = computed(() => (surApercu.value ? [] : champsObligatoires(props.offre).filter(c => c.partie === courante.value.id)))
const avecSocle = computed(() => surPlace && obligatoires.value.some(c => AUTHORIZATION_FIELDS.some(s => s.label === c.label)))
const manquantsEtape = computed(() => (surApercu.value ? [] : champsObligatoires(props.offre).filter(c => c.partie === courante.value.id && !c.ok)))
const alerte = ref(false)
function continuer() {
  aller(etape.value + 1)
}
function suivant() {
  if (manquantsEtape.value.length) {
    alerte.value = true
    return
  }
  continuer()
}
function continuerQuandMeme() {
  etapesControlees.add(cle(courante.value.id))
  alerte.value = false
  continuer()
}
let toReveal = false
function afficherChamps() {
  etapesControlees.add(cle(courante.value.id))
  toReveal = true
  alerte.value = false
}
// Runs once the dialog has closed: before that, the dialog still holds the focus and cancels the scroll.
async function revealFirstMissing(event: Event) {
  if (!toReveal) {
    return
  }
  toReveal = false
  event.preventDefault()
  await nextTick()
  const champ = document.querySelector<HTMLElement>('.corps .champ--manquant')
  champ?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  champ?.querySelector<HTMLElement>('input, textarea, button')?.focus({ preventScroll: true })
}
function choisir(_id: string, n: number) {
  aller(n)
}
defineExpose({ aller, apercu })
</script>

<template>
  <div class="parcours">
    <div class="parcours__nav">
      <NavEtapes
        :offre="offre"
        :active="surApercu ? undefined : courante.id"
        :groupe="surApercu ? undefined : courante.groupe"
        :apercu="{ n: apercu, actif: surApercu }"
        @choisir="choisir"
        @apercu="aller(apercu)"
      />
      <slot name="suivi" />
    </div>

    <div class="principal">
      <div class="tete">
        <p
          v-if="!surApercu"
          class="tete__rang"
        >
          Étape {{ etape }} sur {{ etapes.length }}
        </p>
        <h2 class="tete__titre">
          {{ surApercu ? 'Aperçu et publication' : courante.titre }}
        </h2>
        <template v-if="!surApercu">
          <div
            class="tete__progression"
            aria-hidden="true"
          >
            <span
              v-for="n in etapes.length"
              :key="n"
              :class="{ fait: n <= etape }"
            />
          </div>
          <p class="tete__suivante">
            <strong>{{ etape < etapes.length ? 'Étape suivante :' : 'Ensuite :' }}</strong> {{ titreSuivante }}
          </p>
        </template>
        <p class="tete__aide">
          {{ surApercu ? 'Relisez l\'offre telle que les candidats la verront, puis publiez-la.' : courante.aide }}
        </p>
        <p
          v-if="obligatoires.length"
          class="tete__legende"
        >
          <span><abbr
            class="tete__etoile"
            title="obligatoire"
          >*</abbr> Champ obligatoire pour publier</span>
          <span v-if="avecSocle && authorizationMark === 'icon'"><CspIcon
            name="ri:shield-check-line"
            :size="14"
          /> Nécessaire à la demande d'autorisation</span>
        </p>
      </div>

      <div
        v-if="surApercu"
        class="corps corps--apercu"
      >
        <slot name="apercu" />
      </div>
      <fieldset
        v-else
        class="corps"
        :disabled="lectureSeule"
      >
        <FormEtape
          :offre="offre"
          :partie="courante.id"
        />
      </fieldset>

      <div class="nav">
        <CspButton
          v-if="etape > 1"
          label="Précédent"
          variant="secondary"
          icon="ri:arrow-left-line"
          is-icon-left
          @click="aller(etape - 1)"
        />
        <span class="nav__espace" />
        <p
          v-if="allegee && !derniere && etatEtape.reste"
          class="nav__etat"
          :class="{ 'nav__etat--erreur': etatEtape.invalides }"
        >
          <CspIcon
            v-if="etatEtape.invalides"
            name="ri:error-warning-fill"
            :size="16"
          />
          <TexteEtoile :texte="etatEtape.texte" />
        </p>
        <CspButton
          v-if="demandePossible"
          label="Demander l'autorisation"
          variant="secondary"
          icon="ri:send-plane-line"
          is-icon-left
          @click="emit('demander')"
        />
        <CspButton
          v-if="!derniere"
          :label="nextActionLabel"
          icon="ri:arrow-right-line"
          :title="`Étape suivante : ${titreSuivante}`"
          @click="suivant"
        />
        <slot
          v-else
          name="fin"
        />
      </div>
      <slot
        v-if="derniere"
        name="sous-fin"
      />
    </div>

    <CspDialog
      v-model:open="alerte"
      title="Vous n'avez pas rempli tous les champs obligatoires"
      size="md"
      @close-auto-focus="revealFirstMissing"
    >
      <p class="alerte__texte">
        {{ manquantsEtape.length > 1 ? `${manquantsEtape.length} champs obligatoires sont vides` : '1 champ obligatoire est vide' }} sur cette étape.
        Vous pourrez les remplir plus tard : ils seront nécessaires pour {{ courante.id === 'demande' ? 'demander l\'autorisation' : 'publier l\'offre' }}.
      </p>
      <template #footer>
        <CspButton
          label="Continuer quand même"
          variant="secondary"
          @click="continuerQuandMeme"
        />
        <CspButton
          label="Afficher les champs"
          @click="afficherChamps"
        />
      </template>
    </CspDialog>
  </div>
</template>

<style scoped lang="scss">
@use '../../shared/zones' as z;

.parcours {
  @include z.zones;
}

.principal {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-8);
  min-width: 0;
}

.tete__rang {
  margin: 0 0 var(--csp-space-1);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

// DSFR stepper on a narrow screen, where the list of steps is folded. With the list visible, it would repeat it.
.tete__progression,
.tete__suivante {
  display: none;

  @media (width <= 64rem) {
    display: flex;
  }
}

.tete__progression {
  gap: var(--csp-space-2);
  margin-top: var(--csp-space-3);

  span {
    flex: 1;
    height: 0.5rem;
    background: var(--background-contrast-grey);

    &.fait {
      background: var(--background-active-blue-france);
    }
  }
}

.tete__suivante {
  gap: var(--csp-space-1);
  margin: var(--csp-space-3) 0 var(--csp-space-5);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.tete__legende {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-1) var(--csp-space-4);
  margin: var(--csp-space-4) 0 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);

  span {
    display: inline-flex;
    align-items: center;
    gap: var(--csp-space-1);
  }
}

.tete__etoile {
  color: var(--text-default-error);
  text-decoration: none;
}

.tete__titre {
  margin: 0;
  font-size: var(--csp-font-size-xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.3;
  color: var(--text-title-grey);
}

.tete__aide {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.parcours__nav {
  position: sticky;
  top: var(--csp-space-4);
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  max-height: calc(100vh - var(--csp-space-8));
  overflow-y: auto;

  // Les étapes et le suivi de la demande défilent ensemble (Alice, 11/12/2026).
  :deep(.etapes) {
    position: static;
  }

  @media (width <= 64rem) {
    position: static;
  }
}

.corps {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.nav {
  position: sticky;
  bottom: 0;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-3);
  padding-block: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);

  // Covers the error bar that a field draws in the left margin.
  box-shadow: calc(-1 * var(--csp-space-4)) 0 0 var(--background-default-grey);
}

.nav__espace {
  flex: 1;
}

// On a phone the bar stays at the end of the form: stuck to the bottom, it would hide the field being typed in.
@media (width <= 48rem) {
  .nav {
    position: static;
  }
}

.nav__etat {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);

  &--erreur {
    color: var(--text-default-error);
  }
}

.alerte__texte {
  margin: 0;
}
</style>
