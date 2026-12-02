<script setup lang="ts">
import type { Candidature } from '../../data/donnees'
import { computed, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import CspToaster from '@/components/base/CspToast/CspToaster.vue'
import { useToast } from '@/composables/ui/useToast'
import { modeleConseille, MODELES, MOTIFS, nomComplet, ORGANISME, remplir, useRecrutement } from '../../data/donnees'
import RecrutementKanban from '../../shared/RecrutementKanban.vue'

// Variante C — refuser, puis écrire (Alice, 02/12/2026). La fenêtre de refus garde le motif (interne) et dit
// clairement qu'aucun message ne part. Une fois le refus validé, la messagerie de la candidature s'ouvre avec le
// modèle de refus déjà rempli : on relit, on adapte, on envoie dans la conversation habituelle (demande de Culture :
// « lui ouvrir la messagerie »). Si on remet à plus tard, la carte signale « Candidat pas encore prévenu ».

const { parColonne, refuser, marquerPrevenu } = useRecrutement()
const { addToast } = useToast()

const MODELES_OPTIONS = MODELES.map(m => ({ value: m.id, label: m.nom }))

// --- Étape 1 : la fenêtre de refus ---
const fenetre = ref(false)
const cibles = ref<Candidature[]>([])
const motif = ref<string>()
const essai = ref(false)
const premier = computed(() => cibles.value[0] ?? { prenom: '', nom: '', id: '' })

function ouvrir(candidatures: Candidature[]) {
  cibles.value = candidatures
  motif.value = undefined
  essai.value = false
  fenetre.value = true
}

function validerRefus() {
  essai.value = true
  if (!motif.value) {
    return
  }
  const modele = modeleConseille(cibles.value)
  refuser(cibles.value.map(c => c.id), motif.value, 'non')
  fenetre.value = false
  ouvrirMessagerie(cibles.value, modele)
}

// --- Étape 2 : la messagerie, avec le modèle de refus prêt à relire ---
const messagerie = ref(false)
const destinataires = ref<Candidature[]>([])
const modele = ref('dossier')
const objet = ref('')
const corps = ref('')

function charger(id: string) {
  const m = MODELES.find(x => x.id === id)
  if (m) {
    objet.value = m.objet
    corps.value = m.corps
  }
}

function ouvrirMessagerie(candidatures: Candidature[], idModele: string) {
  destinataires.value = candidatures
  modele.value = idModele
  charger(idModele)
  messagerie.value = true
}

function changerModele(id: string | undefined) {
  if (id) {
    modele.value = id
    charger(id)
  }
}

const seul = computed(() => destinataires.value.length === 1 ? destinataires.value[0] : undefined)
const titreMessagerie = computed(() => (seul.value ? `Messagerie · ${nomComplet(seul.value)}` : `Message aux ${destinataires.value.length} candidats refusés`))

function envoyer() {
  marquerPrevenu(destinataires.value.map(c => c.id))
  addToast({
    variant: 'success',
    title: destinataires.value.length > 1 ? `${destinataires.value.length} messages envoyés` : 'Message envoyé',
    description: 'Le candidat le retrouve dans son espace et reçoit une notification par courriel.',
  })
  messagerie.value = false
}

function plusTard() {
  messagerie.value = false
  addToast({
    variant: 'warning',
    title: 'Candidat pas encore prévenu',
    description: 'Le refus est enregistré, mais aucun message n\'est parti. Vous pourrez écrire depuis la carte.',
  })
}

function fermerMessagerie(ouverte: boolean) {
  if (!ouverte && messagerie.value) {
    plusTard()
  }
}
</script>

<template>
  <CspToaster>
    <RecrutementKanban
      :par-colonne="parColonne"
      avec-ecrire
      @refuser="ouvrir"
      @ecrire="c => ouvrirMessagerie([c], 'dossier')"
    />

    <CspDialog
      v-model:open="fenetre"
      :title="cibles.length > 1 ? `Refuser ${cibles.length} candidatures` : 'Refus de candidature'"
      size="md"
    >
      <div class="fenetre-refus">
        <p class="fenetre-refus__texte">
          <template v-if="cibles.length > 1">
            Vous refusez {{ cibles.length }} candidatures. Leur statut passe à « Refusée » dans l'espace des candidats.
          </template>
          <template v-else>
            Vous refusez la candidature de {{ nomComplet(premier) }}. Son statut passe à « Refusée » dans son espace
            candidat.
          </template>
        </p>

        <div class="fenetre-refus__motif">
          <CspSelect
            v-model="motif"
            label="Motif du refus"
            :options="MOTIFS"
            placeholder="Choisir un motif"
            :error="essai && !motif"
            error-message="Choisissez un motif pour valider le refus."
          />
          <p class="fenetre-refus__aide">
            <CspBadge
              label="Interne"
              icon="ri:eye-off-line"
              variant="soft"
              size="sm"
            />
            Le motif n'est jamais montré au candidat.
          </p>
        </div>

        <CspCallout
          variant="info"
          title="Aucun message n'est envoyé à ce stade"
          description="Après le refus, la messagerie s'ouvre avec un modèle de refus de votre organisme, prêt à relire avant l'envoi."
        />
      </div>

      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="fenetre = false"
        />
        <CspButton
          label="Valider le refus"
          @click="validerRefus"
        />
      </template>
    </CspDialog>

    <CspDrawer
      :open="messagerie"
      :title="titreMessagerie"
      size="lg"
      @update:open="fermerMessagerie"
    >
      <template #meta>
        <span class="messagerie__statut">
          Candidature refusée · Statut visible par le candidat : <strong>Refusée</strong>
        </span>
      </template>

      <div class="messagerie">
        <ol
          v-if="seul"
          class="fil"
        >
          <li class="bulle bulle--candidat">
            <span class="bulle__auteur">{{ nomComplet(seul) }} · il y a 5 jours</span>
            Bonjour, je vous transmets comme convenu mon dernier entretien professionnel. Bien cordialement.
          </li>
          <li class="bulle bulle--equipe">
            <span class="bulle__auteur">{{ ORGANISME }} · il y a 4 jours</span>
            Merci, nous l'avons bien reçu et revenons vers vous rapidement.
          </li>
        </ol>
        <p
          v-else
          class="messagerie__groupe"
        >
          Un message est envoyé à chacun, dans sa propre conversation, avec son nom :
          {{ destinataires.map(nomComplet).join(', ') }}.
        </p>

        <section class="redaction">
          <div class="redaction__tete">
            <h3 class="redaction__titre">
              Nouveau message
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
            :model-value="seul ? remplir(objet, seul) : objet"
            label="Objet"
            @update:model-value="objet = $event"
          />
          <CspTextarea
            :model-value="seul ? remplir(corps, seul) : corps"
            label="Message"
            :rows="12"
            @update:model-value="corps = $event"
          />
          <p
            v-if="!seul"
            class="redaction__aide"
          >
            {prenom} et {nom} sont remplacés pour chaque candidat.
          </p>
        </section>
      </div>

      <template #footer>
        <CspButton
          label="Plus tard"
          variant="secondary"
          @click="plusTard"
        />
        <CspButton
          :label="destinataires.length > 1 ? `Envoyer les ${destinataires.length} messages` : 'Envoyer le message'"
          icon="ri:send-plane-line"
          is-icon-left
          @click="envoyer"
        />
      </template>
    </CspDrawer>
  </CspToaster>
</template>

<style scoped lang="scss">
.fenetre-refus {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
}

.fenetre-refus__texte {
  margin: 0;
}

.fenetre-refus__motif {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.fenetre-refus__aide {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.messagerie__statut {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.messagerie {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.messagerie__groupe {
  margin: 0;
  font-size: var(--csp-font-size-sm);
}

.fil {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  list-style: none;
}

.bulle {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  max-width: 80%;
  padding: var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
}

.bulle--candidat {
  align-self: flex-start;
  background: var(--background-alt-grey);
}

.bulle--equipe {
  align-self: flex-end;
  background: var(--background-alt-blue-france);
}

.bulle__auteur {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.redaction {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  padding-top: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
}

.redaction__tete {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
}

.redaction__titre {
  margin: 0;
  font-size: 1rem;
}

.redaction__aide {
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
