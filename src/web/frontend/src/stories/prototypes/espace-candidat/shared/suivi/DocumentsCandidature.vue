<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formaterDateCourte, formaterDateLongue } from '../../data/format'
import { documentsEnvoyes } from '../../data/suiviMock'

// Onglet Documents, en lecture seule : d'abord les pièces déposées avec la candidature, puis celles
// envoyées dans les messages. Plus de « Remplacer » ni « Supprimer » (Alice, 30/12/2026) : le
// candidat gère ses pièces depuis la messagerie.
const props = defineProps<{ opportunite: Opportunite }>()

const envoyes = computed(() => documentsEnvoyes(props.opportunite))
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
</style>
