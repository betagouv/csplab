<script setup lang="ts">
import type { Offre } from './store'
import { computed, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspCheckboxGroup from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { champsSocle } from './aide'
import { dupliquer } from './dupliquer'
import { useNav } from './nav'
import { estValideur, le, repondre, retirerDemande, sauvegarder, SOCLE, UTILISATEUR } from './store'
import { etatPreparation, socleComplet } from './suivi'

// Bloc « Autorisation » (doc PO, section 4, « Suivi ») : une ligne par autorisation du circuit, avec les valideurs,
// l'état, la date et le commentaire. Les actions dépendent de la personne : le demandeur retire sa demande ; un valideur
// autorise, demande une correction ou refuse (commentaire obligatoire pour les deux derniers).
// `compact` : en tête du formulaire, seulement ce qui demande l'attention (correction, attente, refus).
const props = defineProps<{ offre: Offre, compact?: boolean }>()
const emit = defineEmits<{ demander: [], references: [] }>()
const { aller, notifier } = useNav()
const o = computed(() => props.offre)

const etat = computed(() => o.value.validationEtat)
// Autorisation que le compte connecté peut donner : en attente, et il en est valideur.
const aMoi = computed(() => (etat.value === 'en_attente' && estValideur(o.value) ? (o.value.validations ?? []).findIndex(v => v.decision === 'attente' && v.valideurs.includes(UTILISATEUR)) : -1))
const demandeur = computed(() => (o.value.creePar || UTILISATEUR) === UTILISATEUR)
const socle = computed(() => champsSocle(o.value))
const socleRemplis = computed(() => socle.value.filter(c => c.ok).length)
const references = computed(() => [o.value.codePoste, o.value.groupeRifseep, o.value.cycleTravail].filter(Boolean).length)

const BADGES = {
  'Brouillon': 'info',
  'Correction demandée': 'warning',
  'En attente d\'autorisation': 'warning',
  'Autorisée': 'success',
  'Prête à publier': 'success',
  'Refusée': 'error',
} as const
const badge = computed(() => {
  const label = etatPreparation(o.value)
  return { label: label === 'Prête à publier' ? 'Autorisée' : label, type: BADGES[label as keyof typeof BADGES] ?? 'info' }
})

function ligne(v: NonNullable<Offre['validations']>[number]): { texte: string, type: 'ok' | 'attente' | 'refus' } {
  if (v.decision === 'accord') {
    return { texte: v.forcee ? `Autorisation forcée par ${v.par} ${le(v.le)}` : `Accord de ${v.par} ${le(v.le)}`, type: 'ok' }
  }
  if (v.decision === 'refus') {
    return { texte: `Refus de ${v.par} ${le(v.le)}`, type: 'refus' }
  }
  return { texte: etat.value === 'en_attente' ? 'En attente' : 'Pas encore demandée', type: 'attente' }
}

// --- Réponse d'un valideur ---
const reponse = ref<'accord' | 'correction' | 'refus' | null>(null)
const commentaire = ref('')
const erreur = ref('')
// Correction : le valideur peut désigner les champs à corriger ; ils seront en erreur chez le demandeur (Alice, 11/12/2026).
const champsCorrection = ref<string[]>([])
const OPTIONS_SOCLE = SOCLE.map(c => ({ value: c.cle, label: c.label }))
const TITRES = { accord: 'Autoriser le recrutement', correction: 'Demander une correction', refus: 'Refuser le recrutement' }
function ouvrir(r: 'accord' | 'correction' | 'refus') {
  reponse.value = r
  commentaire.value = ''
  erreur.value = ''
  champsCorrection.value = []
}
function fermer(v: boolean) {
  if (!v) {
    reponse.value = null
  }
}
function confirmer() {
  const r = reponse.value!
  if (r !== 'accord' && !commentaire.value.trim()) {
    erreur.value = 'Le commentaire est obligatoire.'
    return
  }
  const nom = o.value.validations![aMoi.value]!.nom
  repondre(o.value, aMoi.value, r, UTILISATEUR, commentaire.value.trim() || undefined, champsCorrection.value)
  sauvegarder()
  reponse.value = null
  notifier({
    accord: etat.value === 'validee' ? 'Recrutement autorisé : toutes les autorisations sont accordées.' : `Accord du ${nom} enregistré. L'offre attend les autres autorisations.`,
    correction: 'Correction demandée : l\'offre est revenue au demandeur avec votre commentaire.',
    refus: 'Recrutement refusé. Le demandeur est prévenu.',
  }[r])
}
function retirer() {
  retirerDemande(o.value)
  sauvegarder()
  notifier('Demande retirée : l\'offre est revenue en brouillon.')
}
</script>

<template>
  <!-- Version compacte, en tête du formulaire -->
  <template v-if="compact">
    <!-- Bandeau d'une offre à faire autoriser (Alice, 11/12/2026) : la règle en une phrase, où en est la demande, et
         l'accès au panneau « Demande d'autorisation » qui mène aux champs. -->
    <CspCallout
      v-if="etat === 'non_demandee'"
      :variant="o.correction ? 'warning' : 'info'"
      :title="o.correction ? `Correction demandée par ${o.correction.par} (${o.correction.nom}) ${le(o.correction.le)}` : 'Cette offre doit être autorisée avant d\'être publiée'"
      :description="o.correction ? `« ${o.correction.commentaire} »` : `${socleRemplis} / ${socle.length} informations nécessaires à la demande sont remplies. Elles sont marquées « Pour l'autorisation » dans le formulaire.`"
    >
      <CspButton
        :label="o.correction ? 'Corriger et renvoyer la demande' : 'Voir la demande d\'autorisation'"
        size="sm"
        variant="secondary"
        icon="ri:shield-check-line"
        is-icon-left
        @click="emit('demander')"
      />
    </CspCallout>
    <CspCallout
      v-else-if="etat === 'en_attente' && aMoi < 0"
      variant="info"
      title="En attente d'autorisation"
      description="Pendant l'attente, seuls les valideurs peuvent modifier l'offre. Retirez votre demande pour la modifier."
    />
    <CspCallout
      v-else-if="etat === 'en_attente'"
      variant="info"
      title="Vous êtes valideur de cette offre"
      description="Vous pouvez la corriger et remplir les références du poste avant de répondre, depuis la page de l'offre."
    />
    <CspCallout
      v-else-if="etat === 'refusee'"
      variant="error"
      title="Recrutement refusé"
      description="L'offre reste consultable mais n'est plus modifiable. Pour relancer le recrutement, dupliquez-la."
    />
  </template>

  <section
    v-else
    class="bloc"
    aria-labelledby="bloc-autorisation-titre"
  >
    <header class="bloc__tete">
      <h2
        id="bloc-autorisation-titre"
        class="bloc__titre"
      >
        <CspIcon
          name="ri:shield-check-line"
          :size="20"
        />
        Autorisation de recrutement
      </h2>
      <CspBadge
        :label="badge.label"
        :type="badge.type"
        size="sm"
      />
    </header>

    <CspCallout
      v-if="etat === 'non_demandee' && o.correction"
      variant="warning"
      :title="`Correction demandée par ${o.correction.par} (${o.correction.nom}) ${le(o.correction.le)}`"
      :description="`« ${o.correction.commentaire} »`"
    />

    <ul
      v-if="o.validations?.length"
      class="lignes"
    >
      <li
        v-for="(v, i) in o.validations"
        :key="v.nom"
        class="ligne"
      >
        <span class="ligne__nom">{{ v.nom }}</span>
        <span class="ligne__valideurs">{{ v.valideurs.join(', ') }}</span>
        <span
          class="ligne__etat"
          :class="`ligne__etat--${ligne(v).type}`"
        >
          <CspIcon
            :name="ligne(v).type === 'ok' ? 'ri:checkbox-circle-fill' : ligne(v).type === 'refus' ? 'ri:close-circle-fill' : 'ri:time-line'"
            :size="16"
          />
          {{ ligne(v).texte }}
          <span
            v-if="i === aMoi"
            class="ligne__moi"
          >· à vous de répondre</span>
        </span>
        <q
          v-if="v.commentaire"
          class="ligne__commentaire"
        >{{ v.commentaire }}</q>
      </li>
    </ul>
    <p
      v-else-if="etat === 'non_demandee'"
      class="bloc__texte"
    >
      {{ socleComplet(o) ? 'Les champs nécessaires sont remplis : vous pouvez demander l\'autorisation, ou finir l\'annonce d\'abord.' : 'Pas encore demandée. Remplissez d\'abord les champs nécessaires à la demande.' }}
    </p>

    <!-- Valideur : remplir les références du poste, puis répondre -->
    <div
      v-if="aMoi >= 0"
      class="valideur"
    >
      <p class="bloc__texte">
        <CspIcon
          name="ri:information-line"
          :size="16"
        />
        {{ references === 3 ? 'Références du poste remplies.' : `Références du poste : ${references} / 3 remplies (code poste, groupe RIFSEEP, cycle de travail).` }}
        <button
          type="button"
          class="lien"
          @click="emit('references')"
        >
          {{ references === 3 ? 'Les revoir' : 'Les remplir' }}
        </button>
      </p>
      <div class="actions">
        <CspButton
          label="Autoriser"
          icon="ri:check-line"
          is-icon-left
          @click="ouvrir('accord')"
        />
        <CspButton
          label="Demander une correction"
          variant="secondary"
          @click="ouvrir('correction')"
        />
        <CspButton
          label="Refuser"
          variant="tertiary"
          @click="ouvrir('refus')"
        />
      </div>
    </div>

    <div
      v-else-if="etat === 'en_attente' && demandeur"
      class="actions"
    >
      <CspButton
        label="Retirer ma demande"
        variant="secondary"
        size="sm"
        @click="retirer"
      />
    </div>
    <div
      v-else-if="etat === 'non_demandee' && socleComplet(o)"
      class="actions"
    >
      <CspButton
        label="Demander l'autorisation"
        size="sm"
        icon="ri:send-plane-line"
        is-icon-left
        @click="emit('demander')"
      />
    </div>
    <div
      v-else-if="etat === 'refusee'"
      class="actions"
    >
      <p class="bloc__texte">
        L'offre n'est plus modifiable. Pour relancer le recrutement, dupliquez-la.
      </p>
      <CspButton
        label="Dupliquer l'offre"
        size="sm"
        variant="secondary"
        icon="ri:file-copy-2-line"
        is-icon-left
        @click="dupliquer(o, { aller, notifier })"
      />
    </div>

    <CspDialog
      :open="reponse !== null"
      :title="reponse ? TITRES[reponse] : ''"
      size="md"
      @update:open="fermer"
    >
      <p
        v-if="reponse === 'accord'"
        class="texte"
      >
        {{ references < 3 ? 'Les références du poste ne sont pas toutes remplies. Vous pouvez autoriser quand même.' : 'Votre accord vaut pour l\'autorisation de votre service.' }}
      </p>
      <p
        v-else-if="reponse === 'correction'"
        class="texte"
      >
        L'offre revient au demandeur, avec votre commentaire en tête. Les accords déjà donnés restent acquis.
      </p>
      <CspCheckboxGroup
        v-if="reponse === 'correction'"
        v-model="champsCorrection"
        class="champs-correction"
        label="Champs à corriger (facultatif)"
        name="champs-correction"
        :options="OPTIONS_SOCLE"
      />
      <p
        v-else
        class="texte"
      >
        Le refus est définitif : l'offre ne pourra plus être modifiée. Pour relancer, le demandeur devra la dupliquer.
      </p>
      <CspTextarea
        v-model="commentaire"
        :label="reponse === 'accord' ? 'Commentaire (facultatif)' : 'Commentaire'"
        :rows="3"
        :error="Boolean(erreur)"
        :error-message="erreur || undefined"
      />
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="reponse = null"
        />
        <CspButton
          :label="reponse === 'accord' ? 'Autoriser' : reponse === 'correction' ? 'Demander la correction' : 'Refuser le recrutement'"
          @click="confirmer"
        />
      </template>
    </CspDialog>
  </section>
</template>

<style scoped lang="scss">
.champs-correction {
  margin-bottom: var(--csp-space-5);
}

.bloc {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  padding: var(--csp-space-5) var(--csp-space-6);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
}

.bloc__tete {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
}

.bloc__titre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: 1.125rem;
}

.bloc__texte {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1);
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.lignes {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;
}

.ligne {
  display: grid;
  grid-template-columns: 11rem 14rem minmax(0, 1fr);
  gap: var(--csp-space-1) var(--csp-space-4);
  padding: var(--csp-space-3) 0;
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);

  &:first-child {
    border-top: 0;
  }
}

.ligne__nom {
  font-weight: 700;
}

.ligne__valideurs {
  color: var(--text-mention-grey);
}

.ligne__etat {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1);

  &--ok {
    color: var(--text-default-success);
  }

  &--refus {
    color: var(--text-default-error);
  }

  &--attente {
    color: var(--text-mention-grey);
  }
}

.ligne__moi {
  font-weight: 700;
  color: var(--text-action-high-blue-france);
}

.ligne__commentaire {
  grid-column: 3;
  font-style: italic;
  color: var(--text-default-grey);
}

.valideur {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  padding-top: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
}

.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-3);
}

.lien {
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}

.texte {
  margin: 0 0 var(--csp-space-4);
}
</style>
