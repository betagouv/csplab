<script setup lang="ts">
import type { DonneesCandidature } from '../../data/candidature'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import { offrePrincipale } from '../../data/candidatMock'
import { QUESTIONS } from '../../data/candidature'
import FileDropzone from '../FileDropzone.vue'
import FranceConnectButton from '../mobile/FranceConnectButton.vue'
import QuestionsQualification from '../QuestionsQualification.vue'

// Contenu des étapes de la candidature (Alice, 21/12/2026) : coordonnées (connexion FranceConnect
// si besoin, puis coordonnées modifiables), documents, questions obligatoires, récapitulatif.
// Le cadre (modale ou page), l'indicateur d'étapes et les boutons sont dans CandidatureOffre.vue.
defineProps<{ etape: number, connecte: boolean }>()
const emit = defineEmits<{ connecter: [] }>()
const donnees = defineModel<DonneesCandidature>({ required: true })
const offre = offrePrincipale
</script>

<template>
  <div class="contenu">
    <template v-if="etape === 0 && !connecte">
      <p class="contenu__texte">
        Connectez-vous avec FranceConnect : vos coordonnées seront remplies pour vous, et vous
        pourrez suivre cette candidature depuis votre espace candidat.
      </p>
      <FranceConnectButton @click="emit('connecter')" />
    </template>

    <template v-else-if="etape === 0">
      <CspCallout
        variant="info"
        description="Ces coordonnées proviennent de votre compte FranceConnect. Vous pouvez les mettre à jour."
      />
      <div class="contenu__grille">
        <CspInput
          v-model="donnees.coordonnees.nom"
          label="Nom"
        />
        <CspInput
          v-model="donnees.coordonnees.prenom"
          label="Prénom"
        />
        <CspInput
          v-model="donnees.coordonnees.email"
          type="email"
          label="Adresse email"
        />
        <CspInput
          v-model="donnees.coordonnees.telephone"
          type="tel"
          label="Numéro de téléphone"
        />
        <CspInput
          v-model="donnees.coordonnees.localisation"
          class="contenu__large"
          label="Localisation (facultatif)"
          hint="Ville ou département où vous résidez."
        />
      </div>
    </template>

    <template v-else-if="etape === 1">
      <div class="contenu__piece">
        <p class="contenu__label">
          CV <span class="contenu__mention">(obligatoire)</span>
        </p>
        <FileDropzone
          :file-name="donnees.cv"
          @select="(nom) => donnees.cv = nom"
          @remove="donnees.cv = null"
        />
      </div>
      <div class="contenu__piece">
        <p class="contenu__label">
          Lettre de motivation <span class="contenu__mention">(facultative)</span>
        </p>
        <FileDropzone
          label="Déposez votre lettre de motivation, ou"
          :file-name="donnees.lettre"
          @select="(nom) => donnees.lettre = nom"
          @remove="donnees.lettre = null"
        />
      </div>
    </template>

    <template v-else-if="etape === 2">
      <p class="contenu__texte">
        Toutes les questions sont obligatoires.
      </p>
      <QuestionsQualification
        v-model="donnees.reponses"
        :show-intro="false"
      />
    </template>

    <dl
      v-else
      class="contenu__recap"
    >
      <div>
        <dt>Offre</dt>
        <dd>{{ offre.intitule }} — {{ offre.organisme }}</dd>
      </div>
      <div>
        <dt>Coordonnées</dt>
        <dd>
          {{ donnees.coordonnees.prenom }} {{ donnees.coordonnees.nom }}<br>
          {{ donnees.coordonnees.email }} · {{ donnees.coordonnees.telephone }}
          <template v-if="donnees.coordonnees.localisation">
            <br>{{ donnees.coordonnees.localisation }}
          </template>
        </dd>
      </div>
      <div>
        <dt>CV</dt>
        <dd>{{ donnees.cv }}</dd>
      </div>
      <div>
        <dt>Lettre de motivation</dt>
        <dd>{{ donnees.lettre ?? 'Non fournie' }}</dd>
      </div>
      <div
        v-for="question in QUESTIONS"
        :key="question.cle"
      >
        <dt>{{ question.label }}</dt>
        <dd>{{ donnees.reponses[question.cle] === 'oui' ? 'Oui' : 'Non' }}</dd>
      </div>
    </dl>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.contenu {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.contenu__texte {
  margin: 0;
  color: var(--text-mention-grey);
}

.contenu__grille {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-4);
}

.contenu__piece {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.contenu__label {
  margin: 0;
  font-weight: var(--csp-font-weight-bold);
}

.contenu__mention {
  font-weight: normal;
  color: var(--text-mention-grey);
}

.contenu__recap {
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

@include bp.from(bp.$md) {
  .contenu__grille {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .contenu__large {
    grid-column: 1 / -1;
  }
}
</style>
