<script setup lang="ts">
import type { Offre } from './store'
import { computed, inject, nextTick, provide, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { avancementEtape, champsObligatoires, CLE_MANQUANTS, etapesControlees } from './aide'
import { ETAPES_OFFRE, GROUPES, placementSocle } from './etapes'
import FormEtape from './FormEtape.vue'
import { NAV_ALLEGEE, useNav } from './nav'
import NavEtapes from './NavEtapes.vue'
import { socleComplet } from './suivi'
import SuiviSocle from './SuiviSocle.vue'
import TexteEtoile from './TexteEtoile.vue'

// Formulaire de création, une page par étape (retour Alice du 25/11/2026). À gauche, les étapes regroupées dans les
// deux grandes parties : « Annonce visible du candidat » et « Formulaire de candidature » (et « Diffusion »). Les étapes restent
// cliquables : on n'est jamais bloqué. Une étape est cochée quand ses champs obligatoires sont remplis.
// `lectureSeule` : offre en attente d'autorisation (pour qui n'est pas valideur) ou refusée : tout est désactivé.
const props = defineProps<{ offre: Offre, lectureSeule?: boolean }>()
const emit = defineEmits<{ demander: [] }>()
const etape = defineModel<number>('etape', { default: 1 })
const surPlace = placementSocle.valeur === 'sur_place'
function allerPartie(id: string) {
  aller(ETAPES_OFFRE.findIndex(e => e.id === id) + 1)
}
const { notifier } = useNav()

// Dernière étape « Aperçu et publication » (Alice, 10/12/2026) : après la dernière étape du formulaire, dans la même
// page, avec les boutons au même endroit (« Précédent » à gauche, l'action principale à droite). Elle ne fait pas
// partie des étapes de l'offre (page de l'offre, récapitulatif, champs obligatoires) : seulement du parcours.
const apercu = computed(() => ETAPES_OFFRE.length + 1)
const total = computed(() => ETAPES_OFFRE.length + 1)
const surApercu = computed(() => etape.value === apercu.value)
const courante = computed(() => ETAPES_OFFRE[Math.min(etape.value, ETAPES_OFFRE.length) - 1]!)
const derniere = surApercu
// Variante 2 : depuis la première étape, on peut demander l'autorisation dès que le socle est rempli.
const demandePossible = computed(() => !surPlace && courante.value.id === 'demande' && props.offre.validationEtat === 'non_demandee' && socleComplet(props.offre))
const titreSuivante = computed(() => ETAPES_OFFRE[etape.value]?.titre ?? 'Aperçu et publication')
const suivante = computed(() => ETAPES_OFFRE[etape.value])
const changeDePartie = computed(() => !surApercu.value && suivante.value && suivante.value.groupe !== courante.value.groupe)

function aller(n: number) {
  etape.value = n
  document.querySelectorAll('.ats__main, .csp-page-container').forEach(e => e.scrollTo({ top: 0 }))
}
// « Enregistrer et continuer » (Alice, 10/12/2026). Si des champs obligatoires de l'étape sont vides, une fenêtre
// propose de les afficher (en erreur, la page défile jusqu'au premier) ou de continuer quand même : on n'est jamais
// bloqué. Les étapes ainsi contrôlées gardent leurs champs vides en erreur, jusqu'à ce qu'ils soient remplis.
const cle = (partie: string) => `${props.offre.id}:${partie}`
provide(CLE_MANQUANTS, computed(() => new Set(champsObligatoires(props.offre).filter(c => !c.ok && etapesControlees.has(cle(c.partie))).map(c => c.label))))
// Suivi allégé (test, Alice 10/12/2026) : l'avancement de l'étape, retiré de la navigation, s'affiche près du bouton.
const allegee = inject(NAV_ALLEGEE, false)
const etatEtape = computed(() => {
  const c = surApercu.value ? [] : champsObligatoires(props.offre).filter(x => x.partie === courante.value.id)
  const reste = c.filter(x => !x.ok).length
  const invalides = c.filter(x => x.invalide).length
  return { total: c.length, reste, invalides, texte: avancementEtape(c.length, reste, invalides) }
})
const manquantsEtape = computed(() => (surApercu.value ? [] : champsObligatoires(props.offre).filter(c => c.partie === courante.value.id && !c.ok)))
const alerte = ref(false)
function continuer() {
  notifier(`« ${courante.value.titre} » enregistré.`)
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
async function afficherChamps() {
  etapesControlees.add(cle(courante.value.id))
  alerte.value = false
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
      <!-- Au-dessus des étapes pour rester visible sans défiler (Alice, 11/12/2026) -->
      <SuiviSocle
        v-if="surPlace"
        :offre="offre"
        @aller="allerPartie"
        @demander="emit('demander')"
      />
      <NavEtapes
        :offre="offre"
        :active="surApercu ? undefined : courante.id"
        :groupe="surApercu ? undefined : courante.groupe"
        :apercu="{ n: apercu, actif: surApercu }"
        @choisir="choisir"
        @apercu="aller(apercu)"
      />
    </div>

    <div class="principal">
      <div class="tete">
        <h2 class="tete__titre">
          {{ surApercu ? 'Aperçu et publication' : courante.titre }}
        </h2>
        <p class="tete__aide">
          Étape {{ etape }} sur {{ total }} · {{ surApercu ? 'Relisez l\'offre telle que les candidats la verront, puis publiez-la.' : courante.aide }}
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

      <p
        v-if="changeDePartie"
        class="transition"
      >
        <CspIcon
          name="ri:information-line"
          :size="16"
        />
        Partie {{ GROUPES.findIndex(g => g.id === courante.groupe) + 1 }} terminée. Partie suivante : {{ GROUPES.find(g => g.id === suivante!.groupe)!.titre.toLowerCase() }}.
      </p>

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
          v-if="allegee && !derniere && etatEtape.total"
          class="nav__etat"
          :class="{ 'nav__etat--ok': !etatEtape.reste, 'nav__etat--erreur': etatEtape.invalides }"
        >
          <CspIcon
            v-if="etatEtape.invalides"
            name="ri:error-warning-fill"
            :size="16"
          />
          <CspIcon
            v-else-if="!etatEtape.reste"
            name="ri:checkbox-circle-fill"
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
        <!-- « Enregistrer et continuer », avec une confirmation (retours tests 09/12/2026, Alice 10/12/2026) -->
        <CspButton
          v-if="!derniere"
          label="Enregistrer et continuer"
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
    >
      <p class="alerte__texte">
        {{ manquantsEtape.length > 1 ? `${manquantsEtape.length} champs obligatoires sont vides` : '1 champ obligatoire est vide' }} sur cette étape.
        Vous pourrez les remplir plus tard : ils seront nécessaires pour {{ courante.id === 'demande' || courante.id === 'interne' ? 'demander l\'autorisation' : 'publier l\'offre' }}.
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
.parcours {
  display: grid;
  grid-template-columns: 17rem minmax(0, 1fr);
  gap: var(--csp-space-8);
  align-items: start;
  max-width: 80rem;

  @media (width <= 64rem) {
    grid-template-columns: minmax(0, 1fr);
  }
}

.principal {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  min-width: 0;
}

.tete__titre {
  margin: 0;
  font-size: 1.5rem;
  line-height: 1.3;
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
  padding: var(--csp-space-6) var(--csp-space-8);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
}

// L'aperçu a déjà son cadre : pas de second cadre autour.
.corps--apercu {
  padding: 0;
  border: 0;
  background: none;
}

.transition {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-3);
}

.nav__espace {
  flex: 1;
}

.nav__etat {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);

  &--ok {
    color: var(--text-default-success);
  }

  &--erreur {
    color: var(--text-default-error);
  }
}

.alerte__texte {
  margin: 0;
}
</style>
