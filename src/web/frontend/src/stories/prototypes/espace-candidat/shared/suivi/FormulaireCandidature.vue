<script setup lang="ts">
import type { ReponsesQualification } from '../QuestionsQualification.vue'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import { offrePrincipale } from '../../data/candidatMock'
import { CANDIDAT } from '../../data/suiviMock'
import CandidatureStepper from '../CandidatureStepper.vue'
import FileDropzone from '../FileDropzone.vue'
import FranceConnectButton from '../mobile/FranceConnectButton.vue'
import QuestionsQualification from '../QuestionsQualification.vue'

// Candidature depuis l'offre, dans l'ordre demandé par Alice (19/12/2026) : connexion
// FranceConnect, documents, questions obligatoires, récapitulatif et « Postuler ».
// Déjà connecté, le formulaire s'ouvre sur les documents.
const props = defineProps<{ connecte?: boolean }>()
const emit = defineEmits<{ connecter: [], envoyee: [pieces: { nom: string, taille: string }[]] }>()

const offre = offrePrincipale
const etapes = ['Connexion', 'Documents', 'Questions', 'Récapitulatif']
const etape = ref(props.connecte ? 1 : 0)

const cv = ref<string | null>(null)
const lettre = ref<string | null>(null)
const reponses = ref<ReponsesQualification>({ titulaireFp: '', disponibleSeptembre: '', permisB: '' })

const questions = [
  { cle: 'titulaireFp', label: 'Êtes-vous titulaire de la fonction publique ?' },
  { cle: 'disponibleSeptembre', label: 'Êtes-vous disponible à partir de septembre ?' },
  { cle: 'permisB', label: 'Possédez-vous le permis B ?' },
] as const

const bloque = computed(() => {
  if (etape.value === 1) {
    return !cv.value
  }
  if (etape.value === 2) {
    return questions.some(q => !reponses.value[q.cle])
  }
  return false
})

function connecter() {
  emit('connecter')
  etape.value = 1
}

function continuer() {
  if (etape.value < etapes.length - 1) {
    etape.value += 1
    return
  }
  emit('envoyee', [
    { nom: 'CV', taille: '0,8 Mo' },
    ...(lettre.value ? [{ nom: 'Lettre de motivation', taille: '0,3 Mo' }] : []),
  ])
}
</script>

<template>
  <div class="formulaire">
    <CandidatureStepper
      :steps="etapes"
      :current-index="etape"
    />

    <div class="formulaire__contenu">
      <template v-if="etape === 0">
        <h2 class="formulaire__titre">
          Connectez-vous pour postuler
        </h2>
        <p class="formulaire__aide">
          FranceConnect transmet votre identité au recruteur et vous donne accès à votre espace
          candidat pour suivre cette candidature.
        </p>
        <FranceConnectButton @click="connecter" />
      </template>

      <template v-else-if="etape === 1">
        <h2 class="formulaire__titre">
          Vos documents
        </h2>
        <CspCallout
          variant="info"
          :description="`Connecté avec FranceConnect : ${CANDIDAT}.`"
        />
        <div class="formulaire__piece">
          <p class="formulaire__label">
            CV <span class="formulaire__mention">(obligatoire)</span>
          </p>
          <FileDropzone
            :file-name="cv"
            @select="(nom) => cv = nom"
            @remove="cv = null"
          />
        </div>
        <div class="formulaire__piece">
          <p class="formulaire__label">
            Lettre de motivation <span class="formulaire__mention">(facultative)</span>
          </p>
          <FileDropzone
            label="Déposez votre lettre de motivation, ou"
            :file-name="lettre"
            @select="(nom) => lettre = nom"
            @remove="lettre = null"
          />
        </div>
      </template>

      <template v-else-if="etape === 2">
        <h2 class="formulaire__titre">
          Questions du recruteur
        </h2>
        <p class="formulaire__aide">
          Toutes les questions sont obligatoires.
        </p>
        <QuestionsQualification
          v-model="reponses"
          :show-intro="false"
        />
      </template>

      <template v-else>
        <h2 class="formulaire__titre">
          Récapitulatif
        </h2>
        <dl class="formulaire__recap">
          <div>
            <dt>Offre</dt>
            <dd>{{ offre.intitule }} — {{ offre.organisme }}</dd>
          </div>
          <div>
            <dt>Candidat</dt>
            <dd>{{ CANDIDAT }} — jean.dapel@example.com</dd>
          </div>
          <div>
            <dt>CV</dt>
            <dd>{{ cv }}</dd>
          </div>
          <div>
            <dt>Lettre de motivation</dt>
            <dd>{{ lettre ?? 'Non fournie' }}</dd>
          </div>
          <div
            v-for="question in questions"
            :key="question.cle"
          >
            <dt>{{ question.label }}</dt>
            <dd>{{ reponses[question.cle] === 'oui' ? 'Oui' : 'Non' }}</dd>
          </div>
        </dl>
      </template>
    </div>

    <div
      v-if="etape > 0"
      class="formulaire__pied"
    >
      <CspButton
        v-if="etape > 1"
        variant="secondary"
        label="Retour"
        @click="etape -= 1"
      />
      <span v-else />
      <CspButton
        variant="primary"
        :label="etape === etapes.length - 1 ? 'Postuler' : 'Continuer'"
        :disabled="bloque"
        @click="continuer"
      />
    </div>
  </div>
</template>

<style scoped lang="scss">
.formulaire {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.formulaire__contenu {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.formulaire__titre {
  margin: 0;
  font-size: var(--csp-font-size-xl);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.formulaire__aide {
  margin: 0;
  color: var(--text-mention-grey);
}

.formulaire__piece {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.formulaire__label {
  margin: 0;
  font-weight: var(--csp-font-weight-bold);
}

.formulaire__mention {
  font-weight: normal;
  color: var(--text-mention-grey);
}

.formulaire__recap {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;

  div {
    display: flex;
    flex-direction: column;
    gap: var(--csp-space-1);
    padding-bottom: var(--csp-space-3);
    border-bottom: 1px solid var(--border-default-grey);
  }

  dt {
    font-size: var(--csp-font-size-sm);
    color: var(--text-mention-grey);
  }

  dd {
    margin: 0;
    font-weight: var(--csp-font-weight-bold);
  }
}

.formulaire__pied {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
}
</style>
