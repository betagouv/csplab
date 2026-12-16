<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import ListEditor from '../../shared/ListEditor.vue'
import { PIECES } from './store'

// Paramétrage des candidatures, en deux étapes : « Formulaire » (questions) et « Documents » (pièces demandées). Seulement si
// les candidats postulent dans l'ATS : sinon un message remplace les champs (étape « Mode de candidature », 16/12/2026).
// Une fois l'offre publiée, ce qui est demandé aux candidats est verrouillé (des candidats ont déjà postulé).
// `lecture` : page de l'offre. Mêmes lignes qu'en modification, avec la valeur choisie (Alice, 30/11/2026).
const props = defineProps<{ offre: Offre, partie: 'formulaire' | 'documents', verrouille?: boolean, lecture?: boolean }>()
const figee = computed(() => props.lecture || props.verrouille)
// En lecture, la valeur en texte avec une icône, sans format bouton (Alice, 30/11/2026).
const ICONES: Record<string, string> = { obligatoire: 'ri:checkbox-circle-fill', facultatif: 'ri:checkbox-circle-line', non: 'ri:close-circle-line' }
const o = computed(() => props.offre)

// Posées au candidat au moment où il postule : pas de profil candidat à remplir (retour PO, 26/11/2026).
// Posées par défaut. Le switch n'était pas compris (revue UI, 27/11/2026) : deux choix, présentés comme les documents.
const QUESTIONS_FIXES = [
  // RQTH : reformulée et non posée par défaut, la question était jugée intrusive (retours tests, 09/12/2026).
  { id: 'rqth' as const, question: 'Souhaitez-vous déclarer une RQTH ?', reponses: 'Oui / Non' },
  { id: 'fonctionnaire' as const, question: 'Êtes-vous fonctionnaire ?', reponses: 'Oui / Non' },
]
// Toutes les questions « Non posée » par défaut (retours tests, 09/12/2026).
function affichee(id: 'rqth' | 'fonctionnaire') {
  return o.value.questionsFixes?.[id] === true
}
function choisir(id: 'rqth' | 'fonctionnaire', v: string) {
  o.value.questionsFixes = { ...o.value.questionsFixes, [id]: v === 'posee' }
}
const AFFICHAGES = [
  { value: 'non', label: 'Non posée' },
  { value: 'posee', label: 'Posée' },
]
const horsAts = computed(() => o.value.modeCandidature !== 'ats')

const EXIGENCES = [
  { value: 'non', label: 'Non demandé' },
  { value: 'facultatif', label: 'Facultatif' },
  { value: 'obligatoire', label: 'Obligatoire' },
]
</script>

<template>
  <p
    v-if="verrouille && !lecture && !horsAts"
    class="verrou"
  >
    Offre publiée : ce qui est demandé aux candidats ne peut plus changer, des candidats ont déjà postulé.
  </p>
  <p
    v-if="horsAts"
    class="verrou"
  >
    Rien à remplir ici : les candidats postulent {{ o.modeCandidature === 'courriel' ? 'par courriel' : 'sur une autre plateforme' }}. {{ partie === 'documents' ? 'Les documents' : 'Les questions' }} ne se demandent que pour les candidatures dans l'ATS.
  </p>

  <div
    v-if="!horsAts && partie === 'documents'"
    class="groupe"
  >
    <h3 class="groupe__titre">
      Pièces demandées
    </h3>
    <!-- Retours tests (09/12/2026) : rassurer, d'autres pièces pourront être demandées ensuite -->
    <p class="groupe__desc">
      Vous pourrez demander d'autres pièces aux candidats plus tard, au cours du recrutement, par exemple avant un entretien.
    </p>
    <div class="pieces">
      <div
        v-for="p in PIECES"
        :key="p.id"
        class="piece"
      >
        <span class="piece__nom">{{ p.label }}</span>
        <span
          v-if="figee"
          class="valeur"
          :class="`valeur--${o.pieces[p.id]}`"
        >
          <CspIcon
            :name="ICONES[o.pieces[p.id]]"
            :size="16"
          />
          {{ EXIGENCES.find(e => e.value === o.pieces[p.id])?.label }}
        </span>
        <CspSegmentedControl
          v-else
          v-model="o.pieces[p.id]"
          :legend="p.label"
          hide-legend
          size="sm"
          :options="EXIGENCES"
        />
      </div>
    </div>
  </div>

  <div
    v-if="!horsAts && partie === 'formulaire'"
    class="groupe"
  >
    <h3 class="groupe__titre">
      Questions oui / non
    </h3>
    <p class="groupe__desc">
      Pour chaque question : non posée ou posée. Le candidat répond par oui ou par non.
    </p>
    <div class="pieces">
      <div
        v-for="q in QUESTIONS_FIXES"
        :key="q.question"
        class="piece"
      >
        <span class="piece__nom">{{ q.question }}</span>
        <span
          v-if="figee"
          class="valeur"
          :class="affichee(q.id) ? 'valeur--obligatoire' : 'valeur--non'"
        >
          <CspIcon
            :name="affichee(q.id) ? ICONES.obligatoire : ICONES.non"
            :size="16"
          />
          {{ affichee(q.id) ? 'Posée' : 'Non posée' }}
        </span>
        <CspSegmentedControl
          v-else
          :model-value="affichee(q.id) ? 'posee' : 'non'"
          :legend="q.question"
          hide-legend
          size="sm"
          :options="AFFICHAGES"
          @update:model-value="(v: string) => choisir(q.id, v)"
        />
      </div>
    </div>
  </div>

  <div
    v-if="!horsAts && partie === 'formulaire'"
    class="groupe"
  >
    <h3 class="groupe__titre">
      Questions aux candidats
    </h3>
    <p class="groupe__desc">
      Réponse en texte libre, au moment de la candidature.
    </p>
    <template v-if="figee">
      <ol
        v-if="o.questions.filter(q => q.trim()).length"
        class="questions"
      >
        <li
          v-for="q in o.questions.filter(x => x.trim())"
          :key="q"
        >
          {{ q }}
        </li>
      </ol>
      <p
        v-else
        class="piece__valeur"
      >
        Aucune question
      </p>
    </template>
    <ListEditor
      v-else
      v-model="o.questions"
      label="Questions libres"
      placeholder="Ex. : Quelle expérience avez-vous de la paie publique ?"
      add-label="Ajouter une question"
    />
  </div>
</template>

<style scoped lang="scss">
.groupe {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  max-width: 60rem;

  & + & {
    margin-top: var(--csp-space-3);
    padding-top: var(--csp-space-6);
    border-top: 1px solid var(--border-default-grey);
  }
}

.groupe__titre {
  margin: 0;
  font-size: 1.125rem;
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.4;
  color: var(--text-title-grey);
}

.groupe__desc {
  margin: calc(-1 * var(--csp-space-2)) 0 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.verrou {
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4);
  border-left: 3px solid var(--border-plain-grey);
  background: var(--background-alt-grey);
  font-size: var(--csp-font-size-sm);
}

.pieces {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.piece {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--csp-space-4);
  padding-bottom: var(--csp-space-3);
  border-bottom: 1px solid var(--border-default-grey);

  &:last-child {
    border-bottom: 0;
    padding-bottom: 0;
  }
}

.piece__valeur {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.valeur {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  gap: var(--csp-space-1);
  font-size: 1rem;

  &--obligatoire {
    font-weight: 700;
    color: var(--text-title-grey);

    :deep(svg) {
      color: var(--text-active-blue-france);
    }
  }

  &--facultatif {
    color: var(--text-default-grey);

    :deep(svg) {
      color: var(--text-active-blue-france);
    }
  }

  &--non {
    color: var(--text-mention-grey);
  }
}

.questions {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding-left: var(--csp-space-5);
  font-size: 1rem;
}

.piece__nom {
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
}
</style>
