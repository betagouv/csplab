<script setup lang="ts">
import type { EtapeCircuit } from '../../data/types'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { personne, PERSONNES } from '../../data/referentiels'
import { LIBELLES_STATUT, useOffre } from '../../data/useOffre'
import Disclosure from '../../shared/Disclosure.vue'
import SimulationNote from '../../shared/SimulationNote.vue'
import { ETAPE_DE, ETAPES, useEtapes } from './useEtapes'
import type { CspRadioGroupOption } from '@/components/base/CspRadioGroup/CspRadioGroup.vue'

// Volet « Suivi » : la validation vit ici, dans le fonctionnement global de l'offre,
// et non comme une étape de création. Le circuit vient du paramétrage de l'organisation.
const open = defineModel<boolean>('open', { default: false })

const { state, circuit, etapeEnCours, repondre, simulerContribution } = useOffre()
const { aller } = useEtapes()

const ICONES: Record<EtapeCircuit['statut'], { icon: string, label: string, cls: string }> = {
  a_venir: { icon: 'ri:checkbox-blank-circle-line', label: 'À venir', cls: 'todo' },
  en_attente: { icon: 'ri:time-line', label: 'En attente', cls: 'wait' },
  approuve: { icon: 'ri:checkbox-circle-fill', label: 'Validé', cls: 'ok' },
  corrections: { icon: 'ri:chat-1-line', label: 'Corrections demandées', cls: 'ko' },
}

const remarques = computed(() => [...state.remarques].reverse())
const correction = ref('')
const ouvrirCorrection = ref(false)

function demanderCorrection() {
  if (!correction.value.trim() || !etapeEnCours.value) {
    return
  }
  repondre(etapeEnCours.value.id, 'corrections', { texte: correction.value, stepId: 'offre' })
  correction.value = ''
  ouvrirCorrection.value = false
}

function voir(stepId: keyof typeof ETAPE_DE) {
  open.value = false
  aller(stepId)
}

// --- DAR ---
const avecDar = computed(() => state.besoin.darApplicable === 'oui' && Boolean(state.besoin.darRef))
const darOuverte = ref(false)

// --- Notifications (simulées : aucun courriel envoyé) ---
const FREQUENCES: CspRadioGroupOption<'chaque' | 'cinq' | 'quotidien' | 'aucune'>[] = [
  { value: 'chaque', label: 'À chaque nouvelle candidature' },
  { value: 'cinq', label: 'Toutes les 5 candidatures' },
  { value: 'quotidien', label: 'Un récapitulatif par jour' },
  { value: 'aucune', label: 'Aucun courriel' },
]

// --- Historique : regroupé par jour, une icône par type d'événement ---
function iconeEvenement(texte: string) {
  const t = texte.toLowerCase()
  if (t.includes('créé')) {
    return 'ri:file-add-line'
  }
  if (t.includes('modification')) {
    return 'ri:edit-line'
  }
  if (t.includes('correction')) {
    return 'ri:chat-1-line'
  }
  if (t.includes('soumise') || t.includes('renvoy')) {
    return 'ri:send-plane-line'
  }
  if (t.includes('validée') || t.includes('circuit de validation terminé')) {
    return 'ri:checkbox-circle-line'
  }
  if (t.includes('publiée')) {
    return 'ri:global-line'
  }
  if (t.includes('contribution') || t.includes('complété')) {
    return 'ri:user-shared-line'
  }
  return 'ri:download-2-line'
}
const historique = computed(() => {
  const groupes: { jour: string, evenements: { heure: string, texte: string, icon: string }[] }[] = []
  for (const j of [...state.journal].reverse()) {
    const [jour, heure = ''] = j.date.split(', ')
    let g = groupes.find(x => x.jour === jour)
    if (!g) {
      g = { jour: jour!, evenements: [] }
      groupes.push(g)
    }
    g.evenements.push({ heure, texte: j.texte, icon: iconeEvenement(j.texte) })
  }
  return groupes
})

const ROLES = { gestion: 'Gère le recrutement', evaluation: 'Évalue les candidatures', lecture: 'Consulte' }
const ajoutables = computed(() => PERSONNES.filter(p => !state.equipe.some(m => m.personneId === p.id)))
</script>

<template>
  <CspDrawer
    v-model:open="open"
    title="Suivi de l'offre"
    :description="`${state.reference} · ${LIBELLES_STATUT[state.statut].label}`"
    size="md"
  >
    <div class="suivi">
      <section>
        <h3 class="suivi__h">
          Validation
        </h3>
        <p
          v-if="!circuit.length"
          class="suivi__muted"
        >
          Pas de validation de l'offre prévue par votre organisation<template v-if="state.besoin.darApplicable === 'oui'">
            : la validation porte sur la DAR
          </template>.
        </p>
        <template v-else>
          <p class="suivi__muted">
            Circuit appliqué selon le paramétrage de votre organisation.
          </p>
          <ol class="circuit">
            <li
              v-for="e in circuit"
              :key="e.id"
              :class="`circuit--${ICONES[e.statut].cls}`"
            >
              <CspIcon
                :name="ICONES[e.statut].icon"
                :size="16"
                class="circuit__icon"
              />
              <div class="circuit__body">
                <strong>{{ e.libelle }}</strong>
                <small>{{ personne(e.personneId).nom }} · {{ ICONES[e.statut].label }}<template v-if="e.externe"> avant la création de l'offre</template><template v-else-if="e.date"> · {{ e.date }}</template></small>
                <SimulationNote
                  v-if="etapeEnCours?.id === e.id && (state.statut === 'a_valider' || e.id === 'dar')"
                  :titre="`Réponse de ${personne(e.personneId).nom.split(' ')[0]}`"
                >
                  <CspButton
                    label="Valider"
                    size="sm"
                    @click="repondre(e.id, 'approuve')"
                  />
                  <CspButton
                    v-if="e.id !== 'dar'"
                    label="Demander une correction"
                    size="sm"
                    variant="secondary"
                    @click="ouvrirCorrection = !ouvrirCorrection"
                  />
                </SimulationNote>
                <form
                  v-if="ouvrirCorrection && etapeEnCours?.id === e.id && state.statut === 'a_valider'"
                  class="circuit__form"
                  @submit.prevent="demanderCorrection"
                >
                  <CspTextarea
                    v-model="correction"
                    label="Remarque sur l'offre"
                    :rows="2"
                  />
                  <div>
                    <CspButton
                      type="submit"
                      label="Envoyer"
                      size="sm"
                      :disabled="!correction.trim()"
                    />
                  </div>
                </form>
              </div>
            </li>
          </ol>
        </template>
      </section>

      <section v-if="avecDar">
        <h3 class="suivi__h">
          Demande d'autorisation ({{ state.besoin.darRef }})
        </h3>
        <p class="suivi__muted">
          <template v-if="state.darContenu">
            {{ state.darContenu.statut === 'validee' ? 'Validée' : 'Soumise' }} — {{ state.darContenu.date.toLowerCase() }}<template v-if="state.darContenu.validePar">
              , par {{ personne(state.darContenu.validePar).nom }}
            </template>. Ce contenu n'est plus modifié ; l'offre pour les candidats se rédige à part.
          </template>
          <template v-else-if="state.besoin.darStatut === 'validee'">
            Validée avant la création de ce dossier.
          </template>
          <template v-else>
            En préparation. Elle reprendra la fiche de poste (étape 1) et sera figée au moment de la soumission.
          </template>
        </p>
        <Disclosure
          v-if="state.darContenu"
          v-model:ouvert="darOuverte"
          titre="Contenu de la DAR"
          :resume="`Version ${state.darContenu.statut === 'validee' ? 'validée' : 'soumise'}`"
        >
          <dl class="dar">
            <dt>Intitulé</dt>
            <dd>{{ state.darContenu.intitule }}</dd>
            <dt>Service</dt>
            <dd>{{ state.darContenu.service }}</dd>
            <dt>Localisation</dt>
            <dd>{{ state.darContenu.localisation }}</dd>
            <dt>Postes</dt>
            <dd>
              {{ state.darContenu.nbPostes }}<template v-if="state.darContenu.codesPostes.length">
                ({{ state.darContenu.codesPostes.join(', ') }})
              </template>
            </dd>
            <dt>Missions</dt>
            <dd>{{ state.darContenu.missions || '—' }}</dd>
            <dt>Activités</dt>
            <dd>{{ state.darContenu.activites.join(' ; ') || '—' }}</dd>
            <dt>Compétences</dt>
            <dd>{{ state.darContenu.competences.join(' ; ') || '—' }}</dd>
          </dl>
        </Disclosure>
      </section>

      <section>
        <h3 class="suivi__h">
          Mes notifications
        </h3>
        <CspRadioGroup
          v-model="state.notifications"
          label="Courriel pour les nouvelles candidatures sur cette offre"
          :options="FREQUENCES"
          size="sm"
        />
        <p class="suivi__muted">
          Prototype : aucun courriel n'est envoyé.
        </p>
      </section>

      <section v-if="remarques.length">
        <h3 class="suivi__h">
          Remarques
        </h3>
        <ul class="list">
          <li
            v-for="r in remarques"
            :key="r.id"
          >
            <small>{{ personne(r.auteurId).nom }} · {{ r.date }}<template v-if="r.resolue"> · traitée</template></small>
            <p :class="{ list__done: r.resolue }">
              {{ r.texte }}
            </p>
            <button
              v-if="!r.resolue"
              type="button"
              class="link"
              @click="voir(r.stepId)"
            >
              Aller à « {{ ETAPES.find(x => x.id === ETAPE_DE[r.stepId])?.libelle }} »
            </button>
          </li>
        </ul>
      </section>

      <section v-if="state.contributions.length">
        <h3 class="suivi__h">
          Contributions
        </h3>
        <ul class="list">
          <li
            v-for="c in state.contributions"
            :key="c.id"
          >
            <small>{{ personne(c.personneId).nom }} · {{ c.statut === 'faite' ? 'reçue' : 'en attente' }}</small>
            <p>{{ c.demande }}</p>
            <SimulationNote v-if="c.statut === 'en_attente'">
              <CspButton
                label="Simuler sa réponse"
                size="sm"
                variant="tertiary"
                @click="simulerContribution(c.id)"
              />
            </SimulationNote>
          </li>
        </ul>
      </section>

      <section>
        <h3 class="suivi__h">
          Équipe de recrutement
        </h3>
        <p class="suivi__muted">
          Accès aux candidatures après publication.
        </p>
        <ul class="team">
          <li
            v-for="m in state.equipe"
            :key="m.personneId"
          >
            <span>{{ personne(m.personneId).nom }}<template v-if="m.personneId === 'camille'"> (vous)</template></span>
            <select
              v-model="m.acces"
              class="team__select"
              :aria-label="`Rôle de ${personne(m.personneId).nom}`"
              :disabled="m.personneId === 'camille'"
            >
              <option
                v-for="(l, v) in ROLES"
                :key="v"
                :value="v"
              >
                {{ l }}
              </option>
            </select>
          </li>
        </ul>
        <select
          v-if="ajoutables.length"
          class="team__select team__add"
          aria-label="Ajouter un membre à l'équipe"
          @change="e => { const v = (e.target as HTMLSelectElement).value; if (v) { state.equipe.push({ personneId: v, acces: 'lecture' }); (e.target as HTMLSelectElement).value = '' } }"
        >
          <option value="">
            + Ajouter un membre…
          </option>
          <option
            v-for="p in ajoutables"
            :key="p.id"
            :value="p.id"
          >
            {{ p.nom }} — {{ p.role }}
          </option>
        </select>
      </section>

      <section>
        <h3 class="suivi__h">
          Historique
        </h3>
        <div
          v-for="g in historique"
          :key="g.jour"
          class="histo"
        >
          <p class="histo__jour">
            {{ g.jour }}
          </p>
          <ol class="histo__list">
            <li
              v-for="(e, i) in g.evenements"
              :key="i"
            >
              <CspIcon
                :name="e.icon"
                :size="14"
                class="histo__icon"
              />
              <span class="histo__texte">{{ e.texte }}</span>
              <span class="histo__heure">{{ e.heure }}</span>
            </li>
          </ol>
        </div>
      </section>
    </div>
  </CspDrawer>
</template>

<style scoped lang="scss">
.suivi {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
  font-size: var(--csp-font-size-sm);

  section {
    display: flex;
    flex-direction: column;
    gap: var(--csp-space-2);
  }

  small {
    display: block;
    font-size: var(--csp-font-size-xs);
    color: var(--text-mention-grey);
  }

  p {
    margin: 0;
  }
}

.suivi__h {
  margin: 0;
  font-size: var(--csp-font-size-base);
}

.suivi__muted {
  color: var(--text-mention-grey);
}

.circuit,
.list,
.team,
.journal {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  list-style: none;
}

.circuit li {
  display: flex;
  gap: var(--csp-space-2);
}

.circuit__icon {
  flex-shrink: 0;
  margin-top: 2px;
  color: var(--text-mention-grey);

  .circuit--ok & {
    color: var(--text-default-success);
  }

  .circuit--wait & {
    color: var(--text-action-high-blue-france);
  }
}

.circuit__body {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
}

.circuit__form {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  width: 100%;
}

.list li {
  padding-left: var(--csp-space-3);
  border-left: 2px solid var(--border-default-grey);
}

.list__done {
  color: var(--text-mention-grey);
}

.team li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--csp-space-2);
}

.team__select {
  padding: var(--csp-space-1) var(--csp-space-2);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
  font: inherit;
  font-size: var(--csp-font-size-xs);
  color: var(--text-default-grey);
}

.team__add {
  align-self: stretch;
  max-width: 100%;
}

.histo__jour {
  font-size: var(--csp-font-size-xs) !important;
  font-weight: var(--csp-font-weight-bold);
  text-transform: uppercase;
  color: var(--text-mention-grey);
}

.histo__list {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: var(--csp-space-1) 0 0;
  padding: 0;
  list-style: none;

  li {
    display: flex;
    align-items: flex-start;
    gap: var(--csp-space-2);
  }
}

.histo__icon {
  flex-shrink: 0;
  margin-top: 3px;
  color: var(--text-mention-grey);
}

.histo__texte {
  flex: 1;
}

.histo__heure {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.dar {
  display: grid;
  grid-template-columns: 6rem 1fr;
  gap: var(--csp-space-1) var(--csp-space-3);
  margin: 0;

  dt {
    color: var(--text-mention-grey);
  }

  dd {
    margin: 0;
  }
}

.link {
  align-self: flex-start;
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-xs);
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}
</style>
