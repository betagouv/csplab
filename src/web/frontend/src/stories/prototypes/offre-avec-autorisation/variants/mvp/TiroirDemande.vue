<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { champsSocle, manquesAnnonce } from './aide'
import { ETAPES_OFFRE } from './etapes'
import { useNav } from './nav'
import { champsACorriger, db, demanderValidation, le, metier, sauvegarder } from './store'

// Panneau « Demande d'autorisation » (Alice, 11/12/2026) : il résume la demande et mène aux champs à remplir, sans
// changer la navigation principale. Non modal ; il se ferme quand on va remplir un champ. Ouvert depuis le bouton
// « Demander l'autorisation » (en haut à droite, toujours actif) et depuis le bandeau en tête du formulaire.
// Il remplace l'encart sur les étapes (variante 1) et la fenêtre de confirmation.
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ aller: [partie: PartieOffre, label: string] }>()
const open = defineModel<boolean>('open', { default: false })
const { aller: allerEcran, notifier } = useNav()
const o = computed(() => props.offre)

const aDemander = computed(() => o.value.validationEtat === 'non_demandee')
const date = (d: string) => (/^\d{4}-\d{2}-\d{2}$/.test(d) ? d.split('-').reverse().join('/') : d)
function valeur(label: string): string {
  switch (label) {
    case 'Intitulé de l\'offre': return o.value.titre
    case 'Catégorie': return o.value.categorie
    case 'Métier': return metier(o.value.metier)?.libelle ?? ''
    case 'Statut du poste': return o.value.statutPoste
    case 'Date de vacance': return o.value.dateVacanceInconnue ? 'Non connue' : date(o.value.dateVacance)
    case 'Nombre de postes': return o.value.nbPostes
    case 'Motif de recrutement': return o.value.motifRecrutement
    default: return ''
  }
}
const aCorriger = computed(() => champsACorriger(o.value))
const champs = computed(() => champsSocle(o.value).map(c => ({ ...c, valeur: valeur(c.label), corriger: aCorriger.value.includes(c.label), etape: ETAPES_OFFRE.find(e => e.id === c.partie)?.titre ?? '' })))
const remplis = computed(() => champs.value.filter(c => c.ok).length)
const complet = computed(() => remplis.value === champs.value.length)
const avecAgent = computed(() => ['Remplacement', 'Renouvellement'].includes(o.value.motifRecrutement))
// Les accords déjà donnés (après une correction) restent acquis.
const circuit = computed(() => db.organisme.groupes.map((g) => {
  const v = o.value.validations?.find(x => x.nom === g.nom)
  return { ...g, etat: v?.decision === 'accord' ? `Accord ${le(v.le)}` : o.value.validationEtat === 'en_attente' ? 'En attente' : '' }
}))
const restants = computed(() => manquesAnnonce(o.value).filter(m => m.label !== 'date de fin de publication').length)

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
function envoyer() {
  demanderValidation(o.value)
  sauvegarder()
  open.value = false
  notifier('Autorisation demandée. Les valideurs sont prévenus.')
  allerEcran({ nom: 'offre', id: o.value.id })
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
        variant="warning"
        :title="`Correction demandée par ${o.correction.par} (${o.correction.nom})`"
        :description="`« ${o.correction.commentaire} »`"
      />
      <p class="intro">
        Cette offre doit être autorisée avant d'être publiée. Les services ci-dessous se prononcent sur les informations
        de cette liste. Le reste de l'annonce peut être complété avant ou après la demande.
      </p>

      <section aria-labelledby="tiroir-champs">
        <div class="section__tete">
          <h3
            id="tiroir-champs"
            class="section__titre"
          >
            Ce que les valideurs examinent
          </h3>
          <span
            class="compte"
            :class="{ 'compte--ok': complet }"
          >{{ remplis }} / {{ champs.length }} remplis</span>
        </div>
        <ul class="champs">
          <li
            v-for="c in champs"
            :key="c.label"
            class="champ"
          >
            <CspIcon
              class="champ__icone"
              :class="c.corriger ? 'champ__icone--corriger' : c.ok ? 'champ__icone--ok' : 'champ__icone--manque'"
              :name="c.corriger ? 'ri:error-warning-fill' : c.ok ? 'ri:checkbox-circle-fill' : 'ri:checkbox-blank-circle-line'"
              :size="16"
            />
            <span class="champ__texte">
              <span class="champ__label">{{ c.label }}</span>
              <span
                class="champ__valeur"
                :class="{ 'champ__valeur--vide': !c.ok && !c.corriger }"
              >{{ c.ok || c.corriger ? c.valeur : `À remplir · étape « ${c.etape} »` }}</span>
              <span
                v-if="c.corriger"
                class="champ__corriger"
              >À corriger</span>
            </span>
            <button
              v-if="aDemander"
              type="button"
              class="lien"
              :aria-label="`${c.corriger ? 'Corriger' : c.ok ? 'Modifier' : 'Remplir'} : ${c.label}`"
              @click="aller(c.partie, c.label)"
            >
              {{ c.corriger ? 'Corriger' : c.ok ? 'Modifier' : 'Remplir' }}
            </button>
          </li>
          <li
            v-if="avecAgent"
            class="champ champ--facultatif"
          >
            <span class="champ__texte">
              <span class="champ__label">Agent remplacé · motif de départ</span>
              <span class="champ__valeur">{{ [o.agentRemplace, o.motifDepart].filter(Boolean).join(' · ') || 'Facultatif, non renseigné' }}</span>
            </span>
            <button
              v-if="aDemander"
              type="button"
              class="lien"
              @click="aller('cadre', 'Agent remplacé ou renouvelé')"
            >
              {{ o.agentRemplace ? 'Modifier' : 'Remplir' }}
            </button>
          </li>
        </ul>
      </section>

      <section aria-labelledby="tiroir-circuit">
        <h3
          id="tiroir-circuit"
          class="section__titre"
        >
          Qui autorise
        </h3>
        <ul class="circuit">
          <li
            v-for="g in circuit"
            :key="g.nom"
          >
            <strong>{{ g.nom }}</strong>
            <span class="circuit__valideurs">{{ g.valideurs.join(', ') }}</span>
            <span
              v-if="g.etat"
              class="circuit__etat"
            >{{ g.etat }}</span>
          </li>
        </ul>
        <p class="note">
          Les demandes partent en même temps ; l'accord d'un seul valideur suffit pour chaque service. Ils remplissent
          ensuite le code poste, le groupe RIFSEEP et le cycle de travail. Pendant l'attente, seuls les valideurs peuvent
          modifier l'offre.
        </p>
      </section>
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
          {{ aCorriger.length
            ? `À corriger avant d'envoyer la demande : ${aCorriger.join(', ').toLowerCase()}.`
            : !complet
              ? `Encore ${champs.length - remplis} information${champs.length - remplis > 1 ? 's' : ''} à remplir pour envoyer la demande.`
              : restants ? `Vous pouvez envoyer la demande maintenant, ou finir l'annonce d'abord (${restants} champ${restants > 1 ? 's' : ''} obligatoire${restants > 1 ? 's' : ''} pour publier).`
                : 'Tout est prêt : vous pouvez envoyer la demande.' }}
        </p>
        <CspButton
          label="Envoyer la demande"
          icon="ri:send-plane-line"
          is-icon-left
          :disabled="!complet"
          @click="envoyer"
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

.section__tete {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--csp-space-3);
}

.section__titre {
  margin: 0 0 var(--csp-space-3);
  font-size: 1rem;
}

.compte {
  font-size: var(--csp-font-size-xs);
  font-weight: 700;
  color: var(--text-mention-grey);

  &--ok {
    color: var(--text-default-success);
  }
}

.champs,
.circuit {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;
}

.champ {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-2);
  padding: var(--csp-space-3) 0;
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);

  &--facultatif {
    padding-left: var(--csp-space-6);
  }
}

.champ__icone {
  flex-shrink: 0;
  margin-top: 2px;

  &--ok {
    color: var(--text-default-success);
  }

  &--manque {
    color: var(--text-mention-grey);
  }

  &--corriger {
    color: var(--text-default-error);
  }
}

.champ__texte {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.champ__label {
  font-weight: 700;
}

.champ__valeur {
  overflow-wrap: anywhere;

  &--vide {
    font-style: italic;
    color: var(--text-mention-grey);
  }
}

.champ__corriger {
  font-weight: 700;
  color: var(--text-default-error);
}

.lien {
  flex-shrink: 0;
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.circuit li {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-1) var(--csp-space-3);
  padding: var(--csp-space-2) 0;
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);
}

.circuit__valideurs {
  color: var(--text-mention-grey);
}

.circuit__etat {
  margin-left: auto;
  color: var(--text-default-success);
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
