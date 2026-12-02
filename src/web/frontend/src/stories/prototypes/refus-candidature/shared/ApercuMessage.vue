<script setup lang="ts">
import { ORGANISME } from '../data/donnees'

// Aperçu du message tel que le candidat le reçoit dans son espace (et en notification par courriel).

defineProps<{ destinataire: string, objet: string, corps: string, autres?: number }>()
</script>

<template>
  <figure class="apercu">
    <figcaption class="apercu__legende">
      Ce que recevra le candidat
    </figcaption>
    <div class="apercu__message">
      <dl class="apercu__entete">
        <div>
          <dt>De</dt>
          <dd>{{ ORGANISME }}, via Choisir le service public</dd>
        </div>
        <div>
          <dt>À</dt>
          <dd>
            {{ destinataire }}
            <span
              v-if="autres"
              class="apercu__autres"
            >et {{ autres }} autre{{ autres > 1 ? 's' : '' }} candidat{{ autres > 1 ? 's' : '' }}, chacun avec son nom</span>
          </dd>
        </div>
        <div>
          <dt>Objet</dt>
          <dd><strong>{{ objet }}</strong></dd>
        </div>
      </dl>
      <p class="apercu__corps">
        {{ corps }}
      </p>
    </div>
  </figure>
</template>

<style scoped lang="scss">
.apercu {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
}

.apercu__legende {
  font-size: var(--csp-font-size-xs);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-mention-grey);
}

.apercu__message {
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
  box-shadow: 0 1px 4px rgb(0 0 18 / 8%);
}

.apercu__entete {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4);
  border-bottom: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);

  div {
    display: flex;
    gap: var(--csp-space-2);
  }

  dt {
    min-width: 3.5rem;
    color: var(--text-mention-grey);
  }

  dd {
    margin: 0;
  }
}

.apercu__autres {
  color: var(--text-mention-grey);
}

.apercu__corps {
  margin: 0;
  padding: var(--csp-space-4);
  font-size: var(--csp-font-size-sm);
  line-height: 1.6;
  white-space: pre-line;
}
</style>
