<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { SaveLabelsMode } from './nav'
import { computed, inject, ref, watch } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import { champsSocle, manquesAnnonce } from './aide'
import ApercuCandidat from './ApercuCandidat.vue'
import BandeauAutorisation from './BandeauAutorisation.vue'
import { allerAuChamp as montrerChamp } from './demande'
import { etapesDe } from './etapes'
import GardeSocle from './GardeSocle.vue'
import { SAVE_LABELS, useNav, WITH_AUTHORIZATION } from './nav'
import PageAts from './PageAts.vue'
import ParcoursOffre from './ParcoursOffre.vue'
import { aValiderParMoi, compte, db, heure, peutCreer, sauvegarder, titreAffiche } from './store'
import { etatPreparation, socleComplet } from './suivi'
import TexteEtoile from './TexteEtoile.vue'
import TiroirDemande from './TiroirDemande.vue'

const props = defineProps<{ id: string, etape?: number, demande?: boolean }>()
const { aller, notifier } = useNav()
const o = computed(() => db.offres.find(x => x.id === props.id)!)
const withAuthorization = inject(WITH_AUTHORIZATION, ref(true))
const saveLabels = inject(SAVE_LABELS, ref<SaveLabelsMode>('explicit-save'))
const autorisee = computed(() => !withAuthorization.value || o.value.validationEtat === 'validee')
const aDemander = computed(() => withAuthorization.value && o.value.validationEtat === 'non_demandee')
const demandeOuverte = ref(Boolean(withAuthorization.value && props.demande))
const lectureSeule = computed(() => withAuthorization.value && (o.value.validationEtat === 'refusee' || (o.value.validationEtat === 'en_attente' && !aValiderParMoi(o.value) && !peutCreer())))
const closeActionLabel = computed(() => (saveLabels.value === 'autosave' ? 'Fermer' : 'Enregistrer et quitter'))

// L'étape peut aussi venir de l'adresse (?etape=3) : utile pour montrer ou capturer une étape précise.
const etapeUrl = Number(new URLSearchParams(window.location.search).get('etape')) || undefined
const etape = ref(Math.min(Math.max(props.etape ?? etapeUrl ?? 1, 1), etapesDe(o.value).length + 1))
const parcours = ref<InstanceType<typeof ParcoursOffre>>()
const etapeApercu = computed(() => etapesDe(o.value).length + 1)

const enregistre = ref(heure())
const apercu = ref(false)
watch(o, () => {
  sauvegarder()
  if (saveLabels.value === 'autosave') {
    enregistre.value = heure()
  }
}, { deep: true })
watch(etape, () => {
  enregistre.value = heure()
})

const reste = computed(() => manquesAnnonce(o.value).length)
const statusBadgeLabel = computed(() => {
  if (withAuthorization.value) {
    return etatPreparation(o.value)
  }
  return reste.value ? 'Brouillon' : 'Prête à publier'
})
const authorizationFields = computed(() => champsSocle(o.value))
const authorizationFilledCount = computed(() => authorizationFields.value.filter(c => c.ok).length)
const authorizationButtonLabel = computed(() => (o.value.correction
  ? 'Renvoyer la demande'
  : socleComplet(o.value)
    ? 'Demander l\'autorisation'
    : `Autorisation (${authorizationFilledCount.value}/${authorizationFields.value.length})`))
const peutPublier = computed(() => db.organisme.agents.find(a => a.nom === compte.nom)?.publier)
const source = computed(() => (o.value.origineContenu === 'duplication' ? db.offres.find(x => x.id === o.value.sourceOffreId) : undefined))
const sousTitre = computed(() => [
  `Enregistré à ${enregistre.value}`,
  source.value ? `copie de « ${source.value.titre} »` : '',
].filter(Boolean).join(' · '))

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
  await montrerChamp('.corps', label)
}
function publier() {
  aller({ nom: 'publier', id: o.value.id })
}
</script>

<template>
  <PageAts
    actif="offres"
    largeur="full"
    header-rule
    :titre="titreAffiche(o.titre) || 'Nouvelle offre'"
    :fil="[{ label: 'Mes offres d\'emploi', to: '/offres' }, { label: 'Nouvelle offre' }]"
  >
    <template #meta>
      <p class="statut">
        <CspBadge
          :label="statusBadgeLabel"
          type="new"
          size="sm"
        />
        {{ sousTitre }}
      </p>
    </template>
    <template #actions>
      <CspButton
        label="Aperçu"
        variant="tertiary-no-outline"
        size="sm"
        title="Aperçu candidat"
        @click="apercu = true"
      />
      <CspButton
        :label="closeActionLabel"
        size="sm"
        variant="tertiary-no-outline"
        @click="quitter"
      />
      <CspButton
        v-if="aDemander"
        class="authorization-action"
        :label="authorizationButtonLabel"
        size="sm"
        variant="secondary"
        icon="ri:shield-check-line"
        is-icon-left
        @click="demandeOuverte = true"
      />
      <CspButton
        v-else-if="autorisee"
        :label="peutPublier ? (withAuthorization ? 'Publier' : 'Vérifier et publier') : 'Vérifier l\'offre'"
        size="sm"
        icon="ri:arrow-right-line"
        :disabled="etape === etapeApercu"
        @click="verifier"
      />
    </template>

    <BandeauAutorisation
      v-if="withAuthorization"
      class="bandeau"
      :offre="o"
      @demander="demandeOuverte = true"
      @aller="allerAuChamp"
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
          :label="closeActionLabel"
          variant="secondary"
          @click="quitter"
        />
        <CspButton
          v-if="aDemander"
          :label="o.correction ? 'Renvoyer la demande' : 'Demander l\'autorisation'"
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
      v-if="withAuthorization"
      v-model:open="demandeOuverte"
      :offre="o"
      @aller="allerAuChamp"
    />
    <GardeSocle
      v-if="withAuthorization"
      :offre="o"
    />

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
.statut {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1) var(--csp-space-3);
  margin: 0;
  font-size: var(--csp-font-size-sm);

  :deep(.badge) {
    align-self: center;
  }
  color: var(--text-mention-grey);
}

.authorization-action {
  font-variant-numeric: tabular-nums;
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
