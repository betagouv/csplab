<script setup lang="ts">
import { computed, nextTick, onMounted, ref, useTemplateRef } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'

// Zone de rédaction (question de Marion : « ça ressemble à quoi quand on rédige le message ? »).
// Avec `avecObjet`, elle ouvre une nouvelle conversation : un objet, puis le message.
const props = withDefaults(defineProps<{ avecObjet?: boolean }>(), { avecObjet: false })
const emit = defineEmits<{
  envoyer: [envoi: { objet: string, texte: string, pieces: string[] }]
  annuler: []
}>()

const objet = ref('')
const texte = ref('')
const pieces = ref<string[]>([])
const tente = ref(false)
const erreurFormat = ref('')
const champFichiers = useTemplateRef('champFichiers')
const racine = useTemplateRef('racine')

const FORMATS = ['pdf', 'doc', 'docx', 'odt', 'jpg', 'jpeg', 'png']
const objetManquant = computed(() => props.avecObjet && tente.value && !objet.value.trim())
const texteManquant = computed(() => tente.value && !texte.value.trim())

onMounted(async () => {
  await nextTick()
  racine.value?.querySelector<HTMLElement>('input, textarea')?.focus()
})

function ajouter(event: Event) {
  const champ = event.target as HTMLInputElement
  erreurFormat.value = ''
  for (const fichier of Array.from(champ.files ?? [])) {
    const extension = fichier.name.split('.').pop()?.toLowerCase() ?? ''
    if (FORMATS.includes(extension)) {
      pieces.value.push(fichier.name)
    }
    else {
      erreurFormat.value = `Format non accepté : ${fichier.name}. Formats acceptés : PDF, DOC, DOCX, ODT, JPG, PNG.`
    }
  }
  champ.value = ''
}

function envoyer() {
  tente.value = true
  if ((props.avecObjet && !objet.value.trim()) || !texte.value.trim()) {
    return
  }
  emit('envoyer', { objet: objet.value.trim(), texte: texte.value.trim(), pieces: pieces.value })
}
</script>

<template>
  <form
    ref="racine"
    class="redaction"
    novalidate
    @submit.prevent="envoyer"
  >
    <CspInput
      v-if="avecObjet"
      v-model="objet"
      label="Objet"
      :error="objetManquant"
      error-message="Indiquez l’objet de votre message."
    />
    <CspTextarea
      v-model="texte"
      label="Votre message"
      :rows="avecObjet ? 6 : 4"
      :error="texteManquant"
      error-message="Écrivez votre message avant de l’envoyer."
    />
    <ul
      v-if="pieces.length"
      class="redaction__pieces"
      aria-label="Pièces jointes"
    >
      <li
        v-for="(piece, i) in pieces"
        :key="`${piece}-${i}`"
      >
        <CspTag
          variant="dismissible"
          size="sm"
          :label="piece"
          :dismiss-label="`Retirer ${piece}`"
          @dismiss="pieces.splice(i, 1)"
        />
      </li>
    </ul>
    <p
      v-if="erreurFormat"
      class="redaction__erreur"
      role="alert"
    >
      {{ erreurFormat }}
    </p>
    <div class="redaction__actions">
      <CspButton
        variant="tertiary-no-outline"
        size="sm"
        icon="ri:attachment-2"
        is-icon-left
        label="Joindre un fichier"
        @click="champFichiers?.click()"
      />
      <span class="redaction__espace" />
      <CspButton
        variant="tertiary"
        size="sm"
        label="Annuler"
        @click="emit('annuler')"
      />
      <CspButton
        type="submit"
        size="sm"
        icon="ri:send-plane-line"
        is-icon-left
        label="Envoyer"
      />
    </div>
    <input
      ref="champFichiers"
      class="redaction__fichier"
      type="file"
      multiple
      accept=".pdf,.doc,.docx,.odt,.jpg,.jpeg,.png"
      tabindex="-1"
      aria-hidden="true"
      @change="ajouter"
    >
  </form>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.redaction {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.redaction__pieces {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}

.redaction__erreur {
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-default-error);
}

.redaction__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
}

.redaction__espace {
  flex: 1;
}

.redaction__fichier {
  display: none;
}

// Téléphone : « Joindre un fichier » sur sa ligne, Annuler et Envoyer ensemble à droite.
@include bp.below(bp.$md) {
  .redaction__espace {
    flex-basis: 100%;
  }

  .redaction__espace + * {
    margin-left: auto;
  }
}
</style>
