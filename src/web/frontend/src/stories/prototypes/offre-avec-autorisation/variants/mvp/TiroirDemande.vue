<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import ChampsDemande from './ChampsDemande.vue'
import { useDemande } from './demande'
import ListeCorrections from './ListeCorrections.vue'
import { useNav } from './nav'
import SuiviDemande from './SuiviDemande.vue'

// Panneau « Demande d'autorisation » du formulaire (Alice, 11/12/2026) : il résume la demande et mène aux champs à
// remplir, sans changer la navigation principale. Non modal ; il se ferme quand on va remplir un champ. Ouvert dès la
// création d'une offre (Alice, 16/12/2026), puis par le bouton « Demander l'autorisation » et le bandeau.
// Sur la page de l'offre, le même contenu est dans l'onglet « Autorisation de recrutement ».
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ aller: [partie: PartieOffre, label: string] }>()
const open = defineModel<boolean>('open', { default: false })
const { aller: allerEcran } = useNav()
const o = computed(() => props.offre)
const { aDemander, aCorriger, complet, libelleEnvoi, etatEnvoi, envoyer } = useDemande(o)

// Le panneau reste ouvert quand on clique ou tape dans le formulaire : il se ferme avec sa croix ou en allant à un champ.
function garderOuvert(e: Event) {
  e.preventDefault()
}
// « Remplir » / « Modifier » ferme le panneau pour laisser toute la place au champ (Alice, 11/12/2026). Le curseur va
// dans le champ, pas sur le bouton qui avait ouvert le panneau.
let versChamp = false
function aller(partie: PartieOffre, label: string) {
  versChamp = true
  open.value = false
  emit('aller', partie, label)
}
function envoyerEtSuivre() {
  envoyer()
  open.value = false
  allerEcran({ nom: 'offre', id: o.value.id, section: 'autorisation' })
}
</script>

<template>
  <CspDrawer
    :open="open"
    title="Demande d'autorisation"
    size="md"
    :modal="false"
    :overlay="false"
    @update:open="(v: boolean) => (open = v)"
    @interact-outside="garderOuvert"
    @close-auto-focus="(e: Event) => { if (versChamp) { e.preventDefault(); versChamp = false } }"
  >
    <div class="tiroir">
      <CspCallout
        v-if="aDemander && o.correction"
        :variant="aCorriger.length ? 'warning' : 'success'"
        :title="`Correction demandée par ${o.correction.par} (${o.correction.nom})`"
      >
        <ListeCorrections
          :offre="o"
          @aller="aller"
        />
      </CspCallout>
      <p class="intro">
        Cette offre doit être autorisée avant d'être publiée. Les services ci-dessous se prononcent sur les informations
        de cette liste. Le reste de l'annonce peut être complété avant ou après la demande.
      </p>
      <ChampsDemande
        :offre="o"
        @aller="aller"
      />
      <div>
        <SuiviDemande :offre="o" />
        <p class="note">
          Les demandes partent en même temps. Les valideurs remplissent ensuite le code poste, le groupe RIFSEEP et le
          cycle de travail. Pendant l'attente, ces informations sont verrouillées ; vous pouvez
          compléter le reste de l'annonce.
        </p>
      </div>
    </div>

    <template
      v-if="aDemander"
      #footer
    >
      <div class="pied">
        <p
          class="pied__texte"
          :class="{ 'pied__texte--ok': complet, 'pied__texte--erreur': aCorriger.length }"
        >
          {{ etatEnvoi }}
        </p>
        <CspButton
          :label="libelleEnvoi"
          icon="ri:send-plane-line"
          is-icon-left
          :disabled="!complet"
          @click="envoyerEtSuivre"
        />
      </div>
    </template>
  </CspDrawer>
</template>

<style scoped lang="scss">
.tiroir {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.intro,
.note {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.note {
  margin-top: var(--csp-space-3);
}

.pied {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.pied__texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);

  &--erreur {
    color: var(--text-default-error);
  }

  &--ok {
    color: var(--text-default-success);
  }
}
</style>
