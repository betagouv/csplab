<script setup lang="ts">
import type { Candidature } from '../../data/donnees'
import { computed, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import CspToaster from '@/components/base/CspToast/CspToaster.vue'
import { useToast } from '@/composables/ui/useToast'
import { modeleConseille, MODELES, MOTIFS, nomComplet, remplir, useRecrutement } from '../../data/donnees'
import ApercuMessage from '../../shared/ApercuMessage.vue'
import RecrutementKanban from '../../shared/RecrutementKanban.vue'

// Variante B — tiroir côte à côte (Alice, 02/12/2026). « Refuser » ouvre un tiroir large : à gauche le motif (interne)
// et le message (modèle de l'organisme, modifiable), à droite l'aperçu de ce que reçoit le candidat, à jour en direct.
// Rien ne part sans « Refuser et envoyer » ; « Refuser sans message » reste possible, la carte le signale ensuite.

const { parColonne, refuser } = useRecrutement()
const { addToast } = useToast()

const ouvert = ref(false)
const cibles = ref<Candidature[]>([])
const motif = ref<string>()
const modele = ref('dossier')
const objet = ref('')
const corps = ref('')
const essai = ref(false)

const MODELES_OPTIONS = MODELES.map(m => ({ value: m.id, label: m.nom }))

function charger(id: string) {
  const m = MODELES.find(x => x.id === id)
  if (m) {
    objet.value = m.objet
    corps.value = m.corps
  }
}

function ouvrir(candidatures: Candidature[]) {
  cibles.value = candidatures
  motif.value = undefined
  modele.value = modeleConseille(candidatures)
  charger(modele.value)
  essai.value = false
  ouvert.value = true
}

function changerModele(id: string | undefined) {
  if (id) {
    modele.value = id
    charger(id)
  }
}

const premier = computed(() => cibles.value[0] ?? { prenom: '', nom: '' })
const titre = computed(() => (cibles.value.length > 1 ? `Refuser ${cibles.value.length} candidatures` : `Refuser la candidature de ${nomComplet(premier.value)}`))
const libelleEnvoi = computed(() => (cibles.value.length > 1 ? `Refuser et envoyer les ${cibles.value.length} messages` : 'Refuser et envoyer le message'))

function valider(avecMessage: boolean) {
  essai.value = true
  if (!motif.value) {
    return
  }
  refuser(cibles.value.map(c => c.id), motif.value, avecMessage ? 'message' : 'non')
  const qui = cibles.value.length > 1 ? `${cibles.value.length} candidatures refusées` : `Candidature de ${nomComplet(premier.value)} refusée`
  addToast({
    variant: 'success',
    title: qui,
    description: avecMessage ? 'Le message de refus a été envoyé.' : 'Aucun message n\'a été envoyé : pensez à prévenir le candidat.',
  })
  ouvert.value = false
}
</script>

<template>
  <CspToaster>
    <RecrutementKanban
      :par-colonne="parColonne"
      @refuser="ouvrir"
    />

    <CspDrawer
      v-model:open="ouvert"
      :title="titre"
      size="xl"
      class="tiroir-refus"
    >
      <div class="tiroir-refus__grille">
        <div class="tiroir-refus__saisie">
          <section class="bloc">
            <div class="bloc__tete">
              <h3 class="bloc__titre">
                1. Motif du refus
              </h3>
              <CspBadge
                label="Interne"
                icon="ri:eye-off-line"
                variant="soft"
                size="sm"
              />
            </div>
            <p class="bloc__aide">
              Le motif sert au suivi de vos recrutements et aux statistiques de la fonction publique. Il n'est jamais
              montré au candidat.
            </p>
            <CspSelect
              v-model="motif"
              label="Motif"
              :options="MOTIFS"
              placeholder="Choisir un motif"
              :error="essai && !motif"
              error-message="Choisissez un motif pour valider le refus."
            />
          </section>

          <section class="bloc">
            <div class="bloc__tete">
              <h3 class="bloc__titre">
                2. Message au candidat
              </h3>
              <CspBadge
                label="Visible du candidat"
                icon="ri:eye-line"
                type="info"
                variant="soft"
                size="sm"
              />
            </div>
            <CspSelect
              :model-value="modele"
              label="Modèle de votre organisme"
              :options="MODELES_OPTIONS"
              @update:model-value="changerModele"
            />
            <CspInput
              v-model="objet"
              label="Objet"
            />
            <CspTextarea
              v-model="corps"
              label="Message"
              :rows="11"
            />
            <p class="bloc__aide">
              {prenom}, {nom} et {offre} sont remplacés pour chaque candidat.
            </p>
          </section>
        </div>

        <ApercuMessage
          class="tiroir-refus__apercu"
          :destinataire="nomComplet(premier)"
          :autres="cibles.length - 1"
          :objet="remplir(objet, premier)"
          :corps="remplir(corps, premier)"
        />
      </div>

      <template #footer>
        <div class="tiroir-refus__pied">
          <CspButton
            label="Refuser sans envoyer de message"
            variant="tertiary-no-outline"
            @click="valider(false)"
          />
          <span class="tiroir-refus__espace" />
          <CspButton
            label="Annuler"
            variant="secondary"
            @click="ouvert = false"
          />
          <CspButton
            :label="libelleEnvoi"
            icon="ri:send-plane-line"
            is-icon-left
            @click="valider(true)"
          />
        </div>
      </template>
    </CspDrawer>
  </CspToaster>
</template>

<style scoped lang="scss">
.tiroir-refus__grille {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: var(--csp-space-6);
  align-items: start;
}

.tiroir-refus__saisie {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.tiroir-refus__apercu {
  position: sticky;
  top: 0;
}

.bloc {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.bloc__tete {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
}

.bloc__titre {
  margin: 0;
  font-size: 1rem;
}

.bloc__aide {
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.tiroir-refus__pied {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
  width: 100%;
}

.tiroir-refus__espace {
  flex: 1;
}
</style>

<style lang="scss">
// Tiroir plus large que « xl » pour tenir la saisie et l'aperçu côte à côte.
.csp-drawer.tiroir-refus {
  --base-drawer-width: 64rem;
}
</style>
