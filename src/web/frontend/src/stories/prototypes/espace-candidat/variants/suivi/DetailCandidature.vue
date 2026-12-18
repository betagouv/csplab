<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import CspBreadcrumb from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import ApercuConversation from '../../shared/suivi/ApercuConversation.vue'
import EtatCandidature from '../../shared/suivi/EtatCandidature.vue'

// Page d'une candidature, d'après les maquettes Figma 83:3034 (avec conversations) et 87:4043 (sans).
defineProps<{ opportunite: Opportunite & { statut: Exclude<Opportunite['statut'], 'sauvegardee'> } }>()
const emit = defineEmits<{
  retour: []
  ouvrirConversation: [id: string]
  nouvelleConversation: []
}>()
</script>

<template>
  <div class="detail">
    <CspBreadcrumb
      class="detail__fil"
      :items="[{ label: 'Accueil', to: '/' }, { label: 'Suivi des opportunités', to: '/suivi' }, { label: opportunite.intitule }]"
    />
    <button
      type="button"
      class="detail__retour"
      @click="emit('retour')"
    >
      <CspIcon
        name="ri:arrow-left-line"
        :size="24"
      />
      <span class="detail__retour-texte">Retour à mes candidatures</span>
    </button>

    <h1 class="detail__titre">
      {{ opportunite.intitule }}
      <span class="detail__organisme">{{ opportunite.organisme }}</span>
    </h1>

    <section class="detail__section">
      <h2 class="detail__sous-titre">
        État de la candidature
      </h2>
      <EtatCandidature
        :statut="opportunite.statut"
        :deposee-le="opportunite.deposeeLe"
      />
    </section>

    <section class="detail__section">
      <div class="detail__entete-section">
        <h2 class="detail__sous-titre">
          Conversations
        </h2>
        <CspButton
          v-if="opportunite.entretien && opportunite.conversations.length"
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:mail-add-line"
          is-icon-left
          label="Nouveau message"
          @click="emit('nouvelleConversation')"
        />
      </div>
      <ApercuConversation
        v-for="conversation in opportunite.conversations"
        :key="conversation.id"
        :conversation="conversation"
        @ouvrir="emit('ouvrirConversation', conversation.id)"
      />
      <template v-if="!opportunite.conversations.length">
        <p class="detail__texte">
          Aucune conversation pour le moment.
        </p>
        <p class="detail__texte">
          Vous retrouverez ici les messages échangés avec le recruteur concernant votre candidature.
        </p>
        <CspButton
          v-if="opportunite.entretien"
          class="detail__ecrire"
          variant="secondary"
          size="sm"
          icon="ri:mail-add-line"
          is-icon-left
          label="Envoyer un message"
          @click="emit('nouvelleConversation')"
        />
      </template>
    </section>

    <section
      v-if="opportunite.pieces?.length"
      class="detail__section"
    >
      <h2 class="detail__sous-titre">
        Ressources
      </h2>
      <ul class="detail__pieces">
        <li
          v-for="piece in opportunite.pieces"
          :key="piece.nom"
          class="detail__piece"
        >
          <CspIcon
            name="ri:file-pdf-2-fill"
            :size="14"
          />
          <span class="detail__piece-nom">
            <strong>{{ piece.nom }}</strong>
            <span class="detail__piece-taille">{{ piece.taille }}</span>
          </span>
          <a
            class="detail__ouvrir"
            href="#"
            @click.prevent
          >Ouvrir<span class="sr-only"> {{ piece.nom }}</span></a>
        </li>
      </ul>
    </section>

    <section class="detail__section">
      <h2 class="detail__sous-titre">
        Offre d’emploi
      </h2>
      <a
        class="detail__lien"
        href="#"
        @click.prevent
      >
        Lien vers l’offre
        <CspIcon
          name="ri:external-link-line"
          :size="16"
        />
      </a>
    </section>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.detail {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.detail .detail__fil {
  display: none;
}

.detail__retour {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  align-self: flex-start;
  padding: var(--csp-space-1) 0;
  border: none;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
  cursor: pointer;

  :deep(svg) {
    width: 1rem;
    height: 1rem;
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.detail__titre {
  display: flex;
  flex-direction: column;
  gap: 0;
  margin: calc(-1 * var(--csp-space-4)) 0 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.detail__organisme {
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-regular);
  line-height: 1.75rem;
  color: var(--text-mention-grey);
}

.detail__section {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.detail__entete-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-2);
}

.detail__sous-titre {
  margin: 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.detail__texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.detail .detail__ecrire {
  align-self: flex-start;
}

.detail__pieces {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.detail__piece {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-2);
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-title-grey);
}

.detail__piece-nom {
  display: flex;
  flex: 1;
  flex-direction: column;
}

.detail__piece-taille {
  color: var(--text-mention-grey);
}

.detail__ouvrir {
  font-weight: var(--csp-font-weight-bold);
  text-decoration: none;
  color: var(--text-action-high-blue-france);

  &:hover {
    text-decoration: underline;
  }
}

.detail__lien {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-space-2);
  align-self: flex-start;
  font-size: var(--csp-font-size-sm);
  line-height: 1.5rem;
  color: var(--text-action-high-blue-france);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

@include bp.from(bp.$md) {
  .detail {
    position: relative;
    gap: var(--csp-space-6);
    max-width: 50rem;
  }

  .detail .detail__fil {
    display: block;
    font-size: var(--csp-font-size-xs);
  }

  .detail__titre {
    gap: var(--csp-space-2);
    margin: 0;
    font-size: 2rem;
    line-height: 2.5rem;
  }

  .detail__organisme {
    font-size: var(--csp-font-size-lg);
  }

  .detail__piece {
    align-items: center;
  }

  .detail__piece-nom {
    flex: 0 1 auto;
    flex-direction: row;
    gap: var(--csp-space-2);
  }
}

@include bp.from(bp.$xl) {
  // Ordinateur : flèche seule, à gauche du titre, comme dans la maquette.
  .detail__retour {
    position: absolute;
    top: 3rem;
    left: -3rem;
    padding: var(--csp-space-2);

    :deep(svg) {
      width: 1.5rem;
      height: 1.5rem;
    }
  }

  .detail__retour-texte {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }
}
</style>
