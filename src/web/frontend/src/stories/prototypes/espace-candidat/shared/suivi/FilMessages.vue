<script setup lang="ts">
import type { Conversation } from '../../data/suiviMock'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterDateHeure, formaterDateLongue } from '../../data/format'
import { MAINTENANT_SUIVI } from '../../data/suiviMock'

// Fil d'une conversation, du plus ancien au plus récent. Pas de statut de lecture des messages du
// candidat (commentaire de Marion, 13 novembre).
defineProps<{ conversation: Conversation }>()
</script>

<template>
  <div class="fil">
    <p class="fil__creation">
      Conversation créée par {{ conversation.creeePar }} le {{ formaterDateLongue(conversation.creeeLe) }}
    </p>
    <article
      v-for="message in conversation.messages"
      :key="message.id"
      class="fil__message"
    >
      <header class="fil__entete">
        <span>
          <strong>{{ message.auteur }}</strong>
          <span class="fil__role">{{ message.role }}</span>
        </span>
        <time class="fil__date">{{ formaterDateHeure(message.envoyeLe, MAINTENANT_SUIVI) }}</time>
      </header>
      <p class="fil__texte">
        {{ message.texte }}
      </p>
      <ul
        v-if="message.pieces?.length"
        class="fil__pieces"
      >
        <li
          v-for="piece in message.pieces"
          :key="piece"
          class="fil__piece"
        >
          <CspIcon
            name="ri:file-pdf-2-fill"
            :size="14"
          />
          {{ piece }}
        </li>
      </ul>
    </article>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

// Texte plus grand sur téléphone (retour de Marion, 30/12/2026) : 16 px pour les messages.
.fil {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
  font-size: var(--csp-font-size-base);
  line-height: 1.375rem;
  color: var(--text-title-grey);

  @include bp.from(bp.$md) {
    font-size: var(--csp-font-size-xs);
    line-height: 1.25rem;
  }
}

.fil__creation {
  margin: 0;
}

.fil__message {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
}

.fil__entete {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0 var(--csp-space-2);
  padding: var(--csp-space-1) var(--csp-space-2);
  background: var(--background-alt-grey);
}

.fil__role {
  margin-left: var(--csp-space-2);
}

.fil__date {
  color: var(--text-disabled-grey);
}

.fil__texte {
  margin: 0;
  padding: 0 var(--csp-space-2);
  white-space: pre-line;
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;

  @include bp.from(bp.$md) {
    font-size: inherit;
    line-height: inherit;
  }
}

.fil__pieces {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
  margin: 0;
  padding: 0 var(--csp-space-2);
  list-style: none;
}

.fil__piece {
  display: flex;
  align-items: center;
  gap: var(--csp-space-1);
  padding: 0 var(--csp-space-2);
  border-radius: 0.75rem;
  background: var(--background-contrast-grey);
}
</style>
