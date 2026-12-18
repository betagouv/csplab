<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { ValidatorWorkspace } from './nav'
import type { Offre } from './store'
import { computed, inject, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import ChampsDemande from './ChampsDemande.vue'
import { useDemande } from './demande'
import { dupliquer } from './dupliquer'
import FormAutorisation from './FormAutorisation.vue'
import ListeCorrections from './ListeCorrections.vue'
import { useNav, VALIDATOR_WORKSPACE } from './nav'
import ReponseValideur from './ReponseValideur.vue'
import { aValiderParMoi, compte, leComplet, peutCreer, retirerDemande, sauvegarder } from './store'
import SuiviDemande from './SuiviDemande.vue'

// Onglet « Autorisation de recrutement » de la page d'une offre (Alice, 16/12/2026), après « Annonce ». Il remplace le
// bloc au-dessus des onglets : d'abord quoi faire, puis ce que les valideurs examinent et où en est chaque service.
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ aller: [partie: PartieOffre, label: string], references: [], completer: [] }>()
const { aller, notifier } = useNav()
const validatorWorkspace = inject(VALIDATOR_WORKSPACE, ref<ValidatorWorkspace>('linked'))
const o = computed(() => props.offre)
const { aDemander, aCorriger, complet, restants, libelleEnvoi, etatEnvoi, envoyer } = useDemande(o)
const etat = computed(() => o.value.validationEtat)
const aMoi = computed(() => aValiderParMoi(o.value))
const demandeur = computed(() => o.value.creePar === compte.nom)
const aide = computed(() => (aMoi.value
  ? 'Vérifiez les informations de la demande, puis répondez.'
  : etat.value === 'non_demandee' && peutCreer()
    ? 'Cette offre doit être autorisée avant d\'être publiée. Le reste de l\'annonce peut être complété avant ou après la demande.'
    : 'Ce que les valideurs examinent, et leurs réponses.'))

function retirer() {
  retirerDemande(o.value)
  sauvegarder()
  notifier('Demande retirée : l\'offre est revenue en brouillon.')
}
</script>

<template>
  <section class="autorisation">
    <header>
      <h2 class="titre">
        <CspIcon
          name="ri:shield-check-line"
          :size="20"
        />
        Autorisation de recrutement
      </h2>
      <p class="aide">
        {{ aide }}
      </p>
    </header>

    <CspCallout
      v-if="aDemander && o.correction"
      :variant="aCorriger.length ? 'warning' : 'success'"
      :title="`Correction demandée par ${o.correction.par} (${o.correction.nom}) ${leComplet(o.correction.le)}`"
      title-as="h3"
    >
      <ListeCorrections
        :offre="o"
        @aller="(p, l) => emit('aller', p, l)"
      />
    </CspCallout>
    <CspCallout
      v-else-if="etat === 'en_attente' && demandeur"
      variant="info"
      title-as="h3"
      :title="`Demande envoyée ${leComplet(o.validationDemandeeLe)}`"
      description="Pendant l'attente, les informations ci-dessous sont verrouillées : pour les modifier, retirez votre demande. Vous pouvez compléter le reste de l'annonce."
    >
      <CspButton
        label="Retirer ma demande"
        variant="secondary"
        size="sm"
        @click="retirer"
      />
    </CspCallout>
    <CspCallout
      v-else-if="etat === 'validee'"
      variant="success"
      title-as="h3"
      :title="`Recrutement autorisé ${leComplet(o.validationObtenueLe)}`"
      :description="restants ? `Il reste ${restants} champ${restants > 1 ? 's' : ''} obligatoire${restants > 1 ? 's' : ''} à remplir avant de publier l'offre.` : 'L\'annonce est complète : l\'offre peut être publiée.'"
    >
      <CspButton
        v-if="restants && peutCreer()"
        label="Compléter l'annonce"
        size="sm"
        @click="emit('completer')"
      />
    </CspCallout>
    <CspCallout
      v-else-if="etat === 'refusee'"
      variant="error"
      title-as="h3"
      title="Recrutement refusé"
      description="L'offre reste consultable mais n'est plus modifiable. Pour relancer le recrutement, dupliquez-la."
    >
      <CspButton
        v-if="peutCreer()"
        label="Dupliquer l'offre"
        size="sm"
        variant="secondary"
        icon="ri:file-copy-2-line"
        is-icon-left
        @click="dupliquer(o, { aller, notifier })"
      />
    </CspCallout>

    <div class="colonnes">
      <div class="principal">
        <div class="cadre">
          <ChampsDemande
            :offre="o"
            @aller="(p, l) => emit('aller', p, l)"
          />
        </div>
        <div
          v-if="aMoi && validatorWorkspace === 'integrated'"
          class="cadre"
        >
          <FormAutorisation
            :offre="o"
            seulement-references
          />
        </div>
      </div>
      <!-- L'action en haut à droite, visible sans faire défiler la liste (Alice, 16/12/2026) -->
      <div class="cote">
        <div
          v-if="aDemander && peutCreer()"
          class="cadre envoi"
        >
          <h3 class="envoi__titre">
            {{ libelleEnvoi }}
          </h3>
          <p
            class="envoi__texte"
            :class="{ 'envoi__texte--ok': complet, 'envoi__texte--erreur': aCorriger.length }"
          >
            {{ etatEnvoi }}
          </p>
          <CspButton
            :label="libelleEnvoi"
            icon="ri:send-plane-line"
            is-icon-left
            :disabled="!complet"
            @click="envoyer"
          />
        </div>
        <div
          v-else-if="aMoi"
          class="cadre envoi"
        >
          <h3 class="envoi__titre">
            Votre réponse
          </h3>
          <ReponseValideur
            :offre="o"
            :inline-references="validatorWorkspace === 'integrated'"
            @references="emit('references')"
          />
        </div>
        <div class="cadre">
          <SuiviDemande :offre="o" />
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped lang="scss">
.autorisation {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  padding-top: var(--csp-space-4);
}

.titre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: 1.5rem;
}

.aide {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.colonnes {
  display: grid;
  grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
  gap: var(--csp-space-5);
  align-items: start;

  @media (width <= 64rem) {
    grid-template-columns: minmax(0, 1fr);
  }
}

.cote {
  position: sticky;
  top: var(--csp-space-4);
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);

  @media (width <= 64rem) {
    position: static;
    order: -1;
  }
}

.principal {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  min-width: 0;
}

.cadre {
  padding: var(--csp-space-5) var(--csp-space-6);
  border: 1px solid var(--border-default-grey);
  border-radius: var(--csp-surface-radius);
  background: var(--background-default-grey);
}

.envoi {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-3);
}

.envoi__titre {
  margin: 0;
  font-size: 1rem;
}

.envoi__texte {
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
