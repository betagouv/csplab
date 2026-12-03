<script setup lang="ts">
import type { Destinataire } from '../../data/modeles'
import { computed, onBeforeUnmount, onMounted, reactive, ref, shallowRef } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { useToast } from '@/composables/ui/useToast'
import AtsApp from '../../../offre-sans-autorisation/variants/mvp/AtsApp.vue'
import { detailCandidature, ETAPES } from '../../../offre-sans-autorisation/vraie-app/candidatures'
import { installerFauxServeur } from '../../../offre-sans-autorisation/vraie-app/faux-serveur'
import { modeleConseille, MODELES, ORGANISME, remplir } from '../../data/modeles'

// Refuser, puis écrire (Alice, 02 et 03/12/2026). Le kanban est celui du prototype « offre-sans-autorisation » (vrais
// écrans de l'application, sans liserés) : on refuse en glissant une carte dans « Refus », ou par la sélection.
// Ce composant se pose par-dessus, sans modifier ni l'application ni l'autre prototype :
// - la vraie fenêtre « Refus de candidature » dit que le motif est interne et qu'aucun message ne part ;
// - une fois le refus enregistré, la messagerie s'ouvre avec un modèle à relire ;
// - la carte refusée dit si le candidat est prévenu, et permet de lui écrire plus tard.

const { addToast } = useToast()
const REFUS = ETAPES.find(e => e.categorie === 'REFUS')?.uuid

// --- Refus enregistré : repéré au passage de l'appel « changer d'étape » ---
const prevenus = reactive(new Map<string, 'message' | 'non'>())
// Destinataires tels qu'avant le refus : leur étape d'origine choisit encore le modèle si on écrit plus tard.
const refuses = new Map<string, Destinataire>()

function destinataire(uuid: string): Destinataire | undefined {
  const d = detailCandidature(uuid)
  return d && { uuid, prenom: d.candidat.prenom, nom: d.candidat.nom, offre: d.recrutement_intitule, etape: d.etape_actuelle.nom }
}

let fetchAvant: typeof fetch | undefined

onMounted(() => {
  installerFauxServeur()
  fetchAvant = globalThis.fetch
  const suivant = fetchAvant
  globalThis.fetch = async (input, init) => {
    const requete = new Request(input, init)
    if (requete.method !== 'PATCH' || !new URL(requete.url).pathname.endsWith('/candidatures/etape')) {
      return suivant(requete)
    }
    const corps = await requete.clone().json() as { etape_cible_uuid: string, candidatures: { candidature_uuid: string }[] }
    const uuids = corps.candidatures.map(c => c.candidature_uuid)
    // Lus avant le changement : l'étape d'origine choisit le modèle de message.
    const concernes = uuids.map(destinataire).filter(d => d !== undefined)
    const reponse = await suivant(requete)
    if (reponse.ok && corps.etape_cible_uuid === REFUS) {
      uuids.forEach(uuid => prevenus.set(uuid, 'non'))
      concernes.forEach(d => refuses.set(d.uuid, d))
      ouvrirMessagerie(concernes)
    }
    else if (reponse.ok) {
      uuids.forEach(uuid => prevenus.delete(uuid))
    }
    placer()
    return reponse
  }
})

// --- Emplacements dans les vrais écrans : la fenêtre de refus et les cartes refusées ---
const fenetre = shallowRef<{ texte: HTMLElement, aide: HTMLElement, phrase: string } | null>(null)
const cartes = shallowRef<{ uuid: string, hote: HTMLElement }[]>([])

function placerFenetre() {
  const corps = document.querySelector<HTMLElement>('.refus-candidature-dialog')
  if (!corps) {
    fenetre.value = null
    return
  }
  if (fenetre.value && corps.contains(fenetre.value.texte)) {
    return
  }
  const description = corps.querySelector<HTMLElement>('.refus-candidature-dialog__description')
  const texte = document.createElement('div')
  const aide = document.createElement('div')
  description?.after(texte)
  corps.append(aide)
  if (description) {
    description.style.display = 'none'
  }
  fenetre.value = { texte, aide, phrase: `${(description?.textContent ?? '').split('. Cette action')[0]?.trim()}.` }
}

function placerCartes() {
  const suivantes = [...prevenus.keys()].flatMap((uuid) => {
    const carte = document.querySelector<HTMLElement>(`.candidature-kanban-card__link[data-candidature-uuid="${uuid}"]`)?.closest<HTMLElement>('.candidature-kanban-card')
    if (!carte) {
      return []
    }
    let hote = carte.querySelector<HTMLElement>(':scope > .refus-hote')
    if (!hote) {
      hote = document.createElement('div')
      hote.className = 'refus-hote'
      carte.append(hote)
    }
    return [{ uuid, hote }]
  })
  const pareil = suivantes.length === cartes.value.length && suivantes.every((c, i) => c.hote === cartes.value[i]?.hote)
  if (!pareil) {
    cartes.value = suivantes
  }
}

function placer() {
  placerFenetre()
  placerCartes()
}

const observateur = new MutationObserver(placer)
observateur.observe(document.body, { childList: true, subtree: true })

onBeforeUnmount(() => {
  observateur.disconnect()
  if (fetchAvant) {
    globalThis.fetch = fetchAvant
  }
})

// --- Messagerie, avec le modèle de refus prêt à relire ---
const messagerie = ref(false)
const destinataires = ref<Destinataire[]>([])
const modele = ref('dossier')
const objet = ref('')
const message = ref('')
const MODELES_OPTIONS = MODELES.map(m => ({ value: m.id, label: m.nom }))

const seul = computed(() => (destinataires.value.length === 1 ? destinataires.value[0] : undefined))
const titre = computed(() => (seul.value ? `Écrire à ${seul.value.prenom} ${seul.value.nom}` : `Écrire aux ${destinataires.value.length} candidats refusés`))

function choisirModele(id: string | undefined) {
  const m = MODELES.find(x => x.id === id)
  if (!m) {
    return
  }
  modele.value = m.id
  // Un seul candidat : le texte est déjà à son nom. Plusieurs : les repères restent, remplacés à l'envoi.
  objet.value = seul.value ? remplir(m.objet, seul.value) : m.objet
  message.value = seul.value ? remplir(m.corps, seul.value) : m.corps
}

function ouvrirMessagerie(liste: Destinataire[]) {
  if (!liste.length) {
    return
  }
  destinataires.value = liste
  choisirModele(modeleConseille(liste))
  messagerie.value = true
}

function ecrire(uuid: string) {
  const d = refuses.get(uuid)
  if (d) {
    ouvrirMessagerie([d])
  }
}

function envoyer() {
  destinataires.value.forEach(d => prevenus.set(d.uuid, 'message'))
  messagerie.value = false
  addToast({ variant: 'success', title: seul.value ? 'Message envoyé' : `${destinataires.value.length} messages envoyés` })
}

function plusTard() {
  messagerie.value = false
  addToast({
    variant: 'warning',
    title: seul.value ? 'Candidat pas encore prévenu' : 'Candidats pas encore prévenus',
    description: 'Le refus est enregistré, aucun message n\'est parti. Vous pouvez écrire depuis la carte.',
  })
}
</script>

<template>
  <AtsApp :depart="{ nom: 'recrutement', id: 'OFF-2026-0131' }" />

  <template v-if="fenetre">
    <Teleport :to="fenetre.texte">
      <p class="refus-texte">
        {{ fenetre.phrase }} Le statut passe à « Refusée » dans l'espace candidat.
      </p>
    </Teleport>
    <Teleport :to="fenetre.aide">
      <div class="refus-aide">
        <p class="refus-interne">
          <CspBadge
            label="Interne"
            icon="ri:eye-off-line"
            variant="soft"
            size="sm"
          />
          Le motif n'est jamais montré au candidat.
        </p>
        <CspCallout
          variant="info"
          title="Aucun message n'est envoyé à ce stade"
          description="Après le refus, la messagerie s'ouvre avec un modèle de votre organisme, à relire avant l'envoi."
        />
      </div>
    </Teleport>
  </template>

  <Teleport
    v-for="c in cartes"
    :key="c.uuid"
    :to="c.hote"
  >
    <div class="refus-carte">
      <CspBadge
        v-if="prevenus.get(c.uuid) === 'message'"
        label="Message envoyé"
        type="success"
        variant="soft"
        size="sm"
      />
      <template v-else>
        <CspBadge
          label="Pas encore prévenu"
          type="warning"
          variant="soft"
          size="sm"
        />
        <CspButton
          label="Écrire au candidat"
          variant="tertiary"
          size="sm"
          @click.stop="ecrire(c.uuid)"
        />
      </template>
    </div>
  </Teleport>

  <CspDrawer
    :open="messagerie"
    :title="titre"
    size="lg"
    @update:open="ouvert => ouvert || plusTard()"
  >
    <div class="redaction">
      <p
        v-if="!seul"
        class="redaction__aide"
      >
        Chacun reçoit son message, à son nom, dans sa propre conversation :
        {{ destinataires.map(d => `${d.prenom} ${d.nom}`).join(', ') }}.
      </p>
      <CspSelect
        :model-value="modele"
        label="Modèle de votre organisme"
        :options="MODELES_OPTIONS"
        @update:model-value="choisirModele"
      />
      <CspInput
        v-model="objet"
        label="Sujet de la conversation"
      />
      <CspTextarea
        v-model="message"
        label="Message"
        :rows="14"
      />
      <p class="redaction__aide">
        Le candidat voit ce message de la part de {{ ORGANISME }}.
        <template v-if="!seul">
          {prenom}, {nom} et {offre} sont remplacés pour chacun.
        </template>
      </p>
    </div>
    <template #footer>
      <CspButton
        label="Plus tard"
        variant="secondary"
        @click="plusTard"
      />
      <CspButton
        :label="seul ? 'Envoyer le message' : `Envoyer les ${destinataires.length} messages`"
        icon="ri:send-plane-fill"
        is-icon-left
        @click="envoyer"
      />
    </template>
  </CspDrawer>
</template>

<style scoped lang="scss">
.refus-texte,
.refus-interne,
.redaction__aide {
  margin: 0;
}

.refus-aide,
.redaction {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.refus-interne {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
}

.refus-interne,
.redaction__aide {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

// Devant le lien qui couvre toute la carte, comme « conversation non lue » dans l'application.
.refus-carte {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-2);
}
</style>
