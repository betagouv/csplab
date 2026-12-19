<script setup lang="ts">
import type { DocumentEnvoye, Opportunite } from '../../data/suiviMock'
import { computed, ref, useTemplateRef } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterDateCourte, formaterDateLongue } from '../../data/format'
import { documentsEnvoyes, remplacerPiece, supprimerPiece } from '../../data/suiviMock'

// Onglet Documents : d'abord les pièces déposées avec la candidature, puis celles envoyées dans les
// messages, que le candidat peut remplacer ou supprimer (demande d'Alice, 19/12/2026).
const props = defineProps<{ opportunite: Opportunite }>()

const envoyes = computed(() => documentsEnvoyes(props.opportunite))

const FORMATS = ['pdf', 'doc', 'docx', 'odt', 'jpg', 'jpeg', 'png']
const champFichier = useTemplateRef('champFichier')
const aRemplacer = ref<DocumentEnvoye>()
const aSupprimer = ref<DocumentEnvoye>()
const erreur = ref('')
const annonce = ref('')

function choisirRemplacement(document: DocumentEnvoye) {
  aRemplacer.value = document
  erreur.value = ''
  champFichier.value?.click()
}

function remplacer(event: Event) {
  const champ = event.target as HTMLInputElement
  const fichier = champ.files?.[0]
  champ.value = ''
  if (!fichier || !aRemplacer.value) {
    return
  }
  const extension = fichier.name.split('.').pop()?.toLowerCase() ?? ''
  if (!FORMATS.includes(extension)) {
    erreur.value = `Format non accepté : ${fichier.name}. Formats acceptés : PDF, DOC, DOCX, ODT, JPG, PNG.`
    return
  }
  remplacerPiece(aRemplacer.value, fichier.name)
  annonce.value = `${aRemplacer.value.nom} remplacé par ${fichier.name}.`
}

function fermerSuppression(ouvert: boolean) {
  if (!ouvert) {
    aSupprimer.value = undefined
  }
}

function supprimer() {
  if (aSupprimer.value) {
    supprimerPiece(aSupprimer.value)
    annonce.value = `${aSupprimer.value.nom} supprimé.`
    aSupprimer.value = undefined
  }
}
</script>

<template>
  <div class="documents">
    <section class="documents__groupe">
      <h2 class="documents__titre">
        Envoyés avec la candidature
      </h2>
      <ul class="documents__liste">
        <li
          v-for="piece in opportunite.pieces"
          :key="piece.nom"
          class="documents__element"
        >
          <CspIcon
            name="ri:file-pdf-2-fill"
            :size="20"
          />
          <div class="documents__contenu">
            <p class="documents__nom">
              {{ piece.nom }}
            </p>
            <p class="documents__meta">
              {{ piece.taille }}<template v-if="opportunite.deposeeLe">
                · déposé le {{ formaterDateLongue(opportunite.deposeeLe) }}
              </template>
            </p>
          </div>
          <CspButton
            label="Voir"
            variant="tertiary"
            size="sm"
            icon="ri:eye-line"
            is-icon-left
          />
        </li>
      </ul>
    </section>

    <section class="documents__groupe">
      <h2 class="documents__titre">
        Envoyés dans vos messages
      </h2>
      <p
        v-if="!envoyes.length"
        class="documents__vide"
      >
        Aucun document envoyé dans vos messages pour le moment.
      </p>
      <ul
        v-else
        class="documents__liste"
      >
        <li
          v-for="document in envoyes"
          :key="`${document.message.id}-${document.nom}`"
          class="documents__element"
        >
          <CspIcon
            name="ri:file-pdf-2-fill"
            :size="20"
          />
          <div class="documents__contenu">
            <p class="documents__nom">
              {{ document.nom }}
            </p>
            <p class="documents__meta">
              Envoyé le {{ formaterDateCourte(document.message.envoyeLe) }} · « {{ document.conversation.titre }} »
            </p>
          </div>
          <div class="documents__actions">
            <CspButton
              label="Voir"
              variant="tertiary"
              size="sm"
              icon="ri:eye-line"
              is-icon-left
            />
            <CspButton
              label="Remplacer"
              variant="tertiary"
              size="sm"
              icon="ri:refresh-line"
              is-icon-left
              @click="choisirRemplacement(document)"
            />
            <CspButton
              label="Supprimer"
              variant="tertiary"
              size="sm"
              icon="ri:delete-bin-line"
              is-icon-left
              @click="aSupprimer = document"
            />
          </div>
        </li>
      </ul>
      <p
        v-if="erreur"
        class="documents__erreur"
        role="alert"
      >
        {{ erreur }}
      </p>
      <input
        ref="champFichier"
        type="file"
        class="documents__champ"
        accept=".pdf,.doc,.docx,.odt,.jpg,.jpeg,.png"
        tabindex="-1"
        aria-hidden="true"
        @change="remplacer"
      >
      <p
        class="documents__annonce"
        aria-live="polite"
      >
        {{ annonce }}
      </p>
    </section>

    <CspDialog
      :open="Boolean(aSupprimer)"
      size="sm"
      title="Supprimer ce document ?"
      :description="aSupprimer ? `${aSupprimer.nom} ne sera plus visible par le recruteur, ni dans la conversation « ${aSupprimer.conversation.titre} ».` : ''"
      @update:open="fermerSuppression"
    >
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="aSupprimer = undefined"
        />
        <CspButton
          label="Supprimer"
          variant="primary"
          @click="supprimer"
        />
      </template>
    </CspDialog>
  </div>
</template>

<style scoped lang="scss">
.documents {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-8);
  max-width: 48rem;
}

.documents__titre {
  margin: 0 0 var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-medium);
  color: var(--text-mention-grey);
}

.documents__liste {
  margin: 0;
  padding: 0;
  list-style: none;
  border: 1px solid var(--border-default-grey);
}

.documents__element {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-3);
  padding: var(--csp-space-3) var(--csp-space-4);

  & + & {
    border-top: 1px solid var(--border-default-grey);
  }
}

.documents__contenu {
  flex: 1;
  min-width: 12rem;
}

.documents__nom {
  margin: 0;
  font-weight: var(--csp-font-weight-medium);
  color: var(--text-title-grey);
}

.documents__meta,
.documents__vide {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.documents__actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-1);
}

.documents__erreur {
  margin: var(--csp-space-2) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-error);
}

.documents__champ,
.documents__annonce {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
</style>
