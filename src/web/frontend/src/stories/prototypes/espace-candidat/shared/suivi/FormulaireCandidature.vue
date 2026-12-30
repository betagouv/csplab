<script setup lang="ts">
import type { DonneesCandidature } from '../../data/candidature'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import { QUESTIONS } from '../../data/candidature'
import FileDropzone from '../FileDropzone.vue'
import FranceConnectButton from '../mobile/FranceConnectButton.vue'
import QuestionsQualification from '../QuestionsQualification.vue'

// Contenu des étapes de la candidature (Alice, 21/12/2026) : coordonnées (connexion FranceConnect
// si besoin, puis coordonnées modifiables), documents, questions obligatoires, récapitulatif.
// Le cadre (modale ou page), l'indicateur d'étapes et les boutons sont dans CandidatureOffre.vue.
defineProps<{ etape: number, connecte: boolean }>()
const emit = defineEmits<{ connecter: [], modifier: [etape: number] }>()
const donnees = defineModel<DonneesCandidature>({ required: true })

const parties = [
  { etape: 0, titre: 'Coordonnées' },
  { etape: 1, titre: 'Documents' },
  { etape: 2, titre: 'Questions' },
]
interface Document { type: string, nom: string | null }
const documents = computed<Document[]>(() => [
  { type: 'CV', nom: donnees.value.cv },
  { type: 'Lettre de motivation', nom: donnees.value.lettre },
])
const apercu = ref<Document | null>(null)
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
        :questions="QUESTIONS"
        :show-intro="false"
      />
    </template>

    <div
      v-else
      class="contenu__recap"
    >
      <!-- Récapitulatif (retour de Marion, 30/12/2026) : un lien « Modifier » par partie, qui mène
           à l'étape puis revient ici, et un aperçu de chaque document. -->
      <section
        v-for="partie in parties"
        :key="partie.etape"
        class="recap__partie"
      >
        <header class="recap__entete">
          <h3 class="recap__titre">
            {{ partie.titre }}
          </h3>
          <CspButton
            variant="tertiary"
            size="sm"
            icon="ri:pencil-line"
            is-icon-left
            label="Modifier"
            :aria-label="`Modifier : ${partie.titre}`"
            @click="emit('modifier', partie.etape)"
          />
        </header>

        <dl
          v-if="partie.etape === 0"
          class="recap__liste"
        >
          <div>
            <dt>Nom</dt>
            <dd>{{ donnees.coordonnees.prenom }} {{ donnees.coordonnees.nom }}</dd>
          </div>
          <div>
            <dt>Adresse email</dt>
            <dd>{{ donnees.coordonnees.email }}</dd>
          </div>
          <div>
            <dt>Numéro de téléphone</dt>
            <dd>{{ donnees.coordonnees.telephone }}</dd>
          </div>
          <div v-if="donnees.coordonnees.localisation">
            <dt>Localisation</dt>
            <dd>{{ donnees.coordonnees.localisation }}</dd>
          </div>
        </dl>

        <ul
          v-else-if="partie.etape === 1"
          class="recap__documents"
        >
          <!-- Pièce non fournie : une simple ligne, pour ne pas ressembler à un document (Alice, 30/12/2026). -->
          <li
            v-for="document in documents"
            :key="document.type"
            class="recap__document"
            :class="{ 'recap__document--absent': !document.nom }"
          >
            <template v-if="!document.nom">
              {{ document.type }} : non fournie
            </template>
            <template v-else>
              <CspIcon
                name="ri:file-pdf-2-fill"
                :size="20"
                class="recap__icone"
              />
              <span class="recap__document-textes">
                <span class="recap__document-type">{{ document.type }}</span>
                <span>{{ document.nom }}</span>
              </span>
              <CspButton
                variant="secondary"
                size="sm"
                icon="ri:eye-line"
                is-icon-left
                label="Aperçu"
                :aria-label="`Aperçu : ${document.type}`"
                @click="apercu = document"
              />
            </template>
          </li>
        </ul>

        <dl
          v-else
          class="recap__liste"
        >
          <div
            v-for="question in QUESTIONS"
            :key="question.cle"
          >
            <dt>{{ question.label }}</dt>
            <dd>{{ donnees.reponses[question.cle] === 'oui' ? 'Oui' : 'Non' }}</dd>
          </div>
        </dl>
      </section>
    </div>

    <CspDialog
      :open="Boolean(apercu)"
      size="md"
      :title="apercu ? `Aperçu : ${apercu.type}` : ''"
      close-label="Fermer l’aperçu"
      @update:open="apercu = null"
    >
      <div
        class="apercu"
        role="img"
        :aria-label="`Aperçu du fichier ${apercu?.nom}`"
      >
        <p class="apercu__nom">
          {{ apercu?.nom }}
        </p>
        <span
          v-for="ligne in 12"
          :key="ligne"
          class="apercu__ligne"
          :style="{ width: `${60 + ((ligne * 37) % 40)}%` }"
        />
      </div>
    </CspDialog>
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
  gap: var(--csp-space-6);
}

.recap__partie {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  padding-bottom: var(--csp-space-6);
  border-bottom: 1px solid var(--border-default-grey);

  &:last-child {
    padding-bottom: 0;
    border-bottom: none;
  }
}

.recap__entete {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-2);
}

.recap__titre {
  margin: 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.recap__liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;

  div {
    display: flex;
    flex-direction: column;
    gap: var(--csp-space-1);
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

.recap__documents {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}

.recap__document {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
  padding: var(--csp-space-3);
  border: 1px solid var(--border-default-grey);
}

.recap__document--absent {
  padding: 0;
  border: none;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.recap__icone {
  flex-shrink: 0;
  color: var(--text-action-high-blue-france);
}

.recap__document-textes {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
  overflow-wrap: anywhere;
  font-size: var(--csp-font-size-sm);
}

.recap__document-type {
  font-weight: var(--csp-font-weight-bold);
}

.apercu {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  min-height: 24rem;
  padding: var(--csp-space-8) var(--csp-space-6);
  border: 1px solid var(--border-default-grey);
  background: var(--background-alt-grey);
}

.apercu__nom {
  margin: 0 0 var(--csp-space-4);
  font-weight: var(--csp-font-weight-bold);
}

.apercu__ligne {
  display: block;
  height: 0.5rem;
  border-radius: 0.25rem;
  background: var(--background-contrast-grey);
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
