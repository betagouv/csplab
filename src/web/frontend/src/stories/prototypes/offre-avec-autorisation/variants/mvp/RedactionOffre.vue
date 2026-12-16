<script setup lang="ts">
import type { PartieOffre } from './etapes'
import { computed, nextTick, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import { manquesAnnonce } from './aide'
import ApercuCandidat from './ApercuCandidat.vue'
import BlocAutorisation from './BlocAutorisation.vue'
import { etapesDe } from './etapes'
import GardeSocle from './GardeSocle.vue'
import { useNav } from './nav'
import PageAts from './PageAts.vue'
import ParcoursOffre from './ParcoursOffre.vue'
import { db, estValideur, heure, sauvegarder, titreAffiche, UTILISATEUR } from './store'
import { etatPreparation, socleComplet } from './suivi'
import TexteEtoile from './TexteEtoile.vue'
import TiroirDemande from './TiroirDemande.vue'

// Créer une offre (retour Alice du 25/11/2026) : formulaire vide (bouton « Créer une offre ») ou pré-rempli
// (« Dupliquer » dans le menu « … » d'une offre), sans écran de choix. Une page par étape. Enregistrement automatique :
// on peut quitter à tout moment. « Publier » s'active dès que tous les champs obligatoires sont remplis.
const props = defineProps<{ id: string, etape?: number }>()
const { aller, notifier } = useNav()
const o = computed(() => db.offres.find(x => x.id === props.id)!)
// Statut qui suit le remplissage (Alice, 30/11/2026) : « Prête à publier » dès que tous les champs obligatoires sont
// remplis. Plus tard, avec le parcours de validation : champs obligatoires remplis et offre validée.
const statut = computed(() => `En préparation · ${etatPreparation(o.value)}`)
// Autorisation (doc PO, section 4) : la demande d'abord, possible dès que le socle est rempli ; publier ensuite.
const autorisee = computed(() => o.value.validationEtat === 'validee')
const aDemander = computed(() => o.value.validationEtat === 'non_demandee')
const demandeOuverte = ref(false)
// En attente : seuls les valideurs modifient l'offre ; refusée : plus modifiable du tout.
const lectureSeule = computed(() => o.value.validationEtat === 'refusee' || (o.value.validationEtat === 'en_attente' && !estValideur(o.value)))

// L'étape peut aussi venir de l'adresse (?etape=3) : utile pour montrer ou capturer une étape précise.
const etapeUrl = Number(new URLSearchParams(window.location.search).get('etape')) || undefined
const etape = ref(Math.min(Math.max(props.etape ?? etapeUrl ?? 1, 1), etapesDe(o.value).length + 1))
const parcours = ref<InstanceType<typeof ParcoursOffre>>()
const etapeApercu = computed(() => etapesDe(o.value).length + 1)

const enregistre = ref(heure())
const apercu = ref(false)
watch(o, () => {
  sauvegarder()
  enregistre.value = heure()
}, { deep: true })

const reste = computed(() => manquesAnnonce(o.value).length)
const peutPublier = computed(() => db.organisme.agents.find(a => a.nom === UTILISATEUR)?.publier)
const source = computed(() => (o.value.origineContenu === 'duplication' ? db.offres.find(x => x.id === o.value.sourceOffreId) : undefined))

function quitter() {
  notifier('Offre enregistrée. Vous pouvez la reprendre à tout moment.')
  aller({ nom: 'offres' })
}
// « Vérifier et publier » (Alice, 10/12/2026) : le bouton de l'en-tête mène à l'étape « Aperçu et publication » ; c'est
// là que l'offre est publiée. Toujours actif : l'étape dit ce qui reste à remplir.
function verifier() {
  parcours.value?.aller(etapeApercu.value)
}
// Depuis le panneau « Demande d'autorisation » (Alice, 11/12/2026) : ouvre l'étape du champ, le fait défiler au milieu
// de l'écran, le signale un instant et y place le curseur. Le panneau reste ouvert.
async function allerAuChamp(partie: PartieOffre, label: string) {
  parcours.value?.aller(etapesDe(o.value).findIndex(e => e.id === partie) + 1)
  await nextTick()
  await nextTick()
  const champ = [...document.querySelectorAll<HTMLElement>('.corps .champ')]
    .find(c => c.querySelector('.champ__label')?.textContent?.trim().startsWith(label))
  if (!champ) {
    return
  }
  champ.scrollIntoView({ behavior: 'smooth', block: 'center' })
  champ.animate([{ backgroundColor: 'var(--background-alt-blue-france)' }, { backgroundColor: 'transparent' }], { duration: 1800, easing: 'ease-out' })
  champ.querySelector<HTMLElement>('input:not([type="hidden"]), textarea, select, [role="combobox"], button[role="radio"], [role="radio"]')?.focus({ preventScroll: true })
}
function publier() {
  aller({ nom: 'publier', id: o.value.id })
}
</script>

<template>
  <PageAts
    actif="offres"
    largeur="full"
    :titre="titreAffiche(o.titre) || 'Nouvelle offre'"
    :sous-titre="source ? `${statut} · copie de « ${source.titre} »` : statut"
    :fil="[{ label: 'Mes offres d\'emploi', to: '/offres' }, { label: 'Nouvelle offre' }]"
  >
    <template #actions>
      <span class="enregistre">Enregistré automatiquement à {{ enregistre }}</span>
      <CspButton
        label="Aperçu candidat"
        size="sm"
        variant="tertiary"
        icon="ri:eye-line"
        is-icon-left
        @click="apercu = true"
      />
      <CspButton
        label="Enregistrer et quitter"
        size="sm"
        variant="secondary"
        @click="quitter"
      />
      <CspButton
        v-if="aDemander"
        label="Demander l'autorisation"
        size="sm"
        icon="ri:send-plane-line"
        is-icon-left
        @click="demandeOuverte = true"
      />
      <CspButton
        v-else-if="autorisee"
        :label="peutPublier ? 'Vérifier et publier' : 'Vérifier l\'offre'"
        size="sm"
        icon="ri:arrow-right-line"
        :disabled="etape === etapeApercu"
        @click="verifier"
      />
    </template>

    <BlocAutorisation
      class="bandeau"
      :offre="o"
      compact
      @demander="demandeOuverte = true"
    />

    <ParcoursOffre
      ref="parcours"
      v-model:etape="etape"
      :offre="o"
      :lecture-seule="lectureSeule"
      @demander="demandeOuverte = true"
    >
      <template #apercu>
        <ApercuCandidat
          :offre="o"
          :organisme="db.organisme.nom"
        />
      </template>
      <template #fin>
        <CspButton
          label="Enregistrer et quitter"
          variant="secondary"
          @click="quitter"
        />
        <CspButton
          v-if="aDemander"
          label="Demander l'autorisation"
          icon="ri:send-plane-line"
          is-icon-left
          @click="demandeOuverte = true"
        />
        <CspButton
          v-else-if="peutPublier"
          label="Publier l'offre"
          icon="ri:send-plane-line"
          is-icon-left
          :disabled="Boolean(reste) || !autorisee"
          @click="publier"
        />
      </template>
      <template #sous-fin>
        <p
          class="etat"
          :class="{ 'etat--ok': !reste && autorisee }"
        >
          <TexteEtoile
            v-if="!autorisee"
            :texte="aDemander
              ? (socleComplet(o) ? 'L\'offre doit être autorisée avant d\'être publiée : demandez l\'autorisation.' : 'L\'offre doit être autorisée avant d\'être publiée. Remplissez d\'abord les champs nécessaires à la demande.')
              : o.validationEtat === 'en_attente' ? 'En attente d\'autorisation : vous pourrez publier l\'offre une fois le recrutement autorisé.' : 'Recrutement refusé : l\'offre ne peut pas être publiée.'"
          />
          <TexteEtoile
            v-else
            :texte="reste
              ? `Encore ${reste} champ${reste > 1 ? 's' : ''} obligatoire${reste > 1 ? 's' : ''} (*) à remplir avant de pouvoir publier.`
              : peutPublier ? 'Tous les champs obligatoires sont remplis : vous pouvez publier l\'offre.' : 'Tous les champs obligatoires sont remplis. Vous n\'avez pas le droit « Publier » : un agent qui l\'a mettra l\'offre en ligne.'"
          />
        </p>
      </template>
    </ParcoursOffre>

    <TiroirDemande
      v-model:open="demandeOuverte"
      :offre="o"
      @aller="allerAuChamp"
    />
    <GardeSocle :offre="o" />

    <CspDrawer
      :open="apercu"
      title="Aperçu candidat"
      description="Mise en page indicative ; elle suit votre saisie."
      size="lg"
      :modal="false"
      :overlay="false"
      @update:open="(v: boolean) => (apercu = v)"
    >
      <ApercuCandidat
        :offre="o"
        :organisme="db.organisme.nom"
      />
    </CspDrawer>
  </PageAts>
</template>

<style scoped lang="scss">
.enregistre {
  align-self: center;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.bandeau {
  max-width: 80rem;
  margin-bottom: var(--csp-space-6);
}

.etat {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
  text-align: right;

  &--ok {
    color: var(--text-default-success);
  }
}
</style>
