<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import LienInfo from '../../shared/LienInfo.vue'
import { champsSocle } from './aide'
import { useNav } from './nav'
import { le, retirerDemande, sauvegarder, UTILISATEUR } from './store'
import { socleComplet } from './suivi'

// Where the authorization request stands, in the left column of the form and of the offer page: what is filled in before
// the request, then one line per authorization.
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ demander: [] }>()
const { notifier } = useNav()

const socle = computed(() => champsSocle(props.offre))
const remplies = computed(() => socle.value.filter(c => c.ok).length)
const demandeur = computed(() => (props.offre.creePar || UTILISATEUR) === UTILISATEUR)
const ETATS = {
  accord: { icone: 'ri:checkbox-circle-fill', type: 'ok' },
  refus: { icone: 'ri:close-circle-fill', type: 'refus' },
  attente: { icone: 'ri:time-line', type: 'attente' },
}
const lignes = computed(() => (props.offre.validations ?? []).map(v => ({
  ...v,
  ...ETATS[v.decision],
  texte: v.decision === 'accord'
    ? `${v.forcee ? 'Autorisation forcée par' : 'Accordé par'} ${v.par} ${le(v.le)}`
    : v.decision === 'refus'
      ? `Refusé par ${v.par} ${le(v.le)}`
      : props.offre.validationEtat === 'non_demandee' ? 'Pas encore demandée' : `En attente de ${v.valideurs.join(' ou ')}`,
})))

function retirer() {
  retirerDemande(props.offre)
  sauvegarder()
  notifier('Demande retirée : l\'offre est revenue en brouillon.')
}
</script>

<template>
  <section
    class="suivi"
    aria-labelledby="suivi-titre"
  >
    <h2
      id="suivi-titre"
      class="suivi__titre"
    >
      Demande d'autorisation
    </h2>
    <ul
      v-if="lignes.length"
      class="suivi__lignes"
    >
      <li
        v-for="l in lignes"
        :key="l.nom"
        class="ligne"
        :class="`ligne--${l.type}`"
      >
        <CspIcon
          :name="l.icone"
          :size="16"
          class="ligne__icone"
        />
        <div>
          <p class="ligne__nom">
            {{ l.nom }}
          </p>
          <p class="ligne__texte">
            {{ l.texte }}
          </p>
          <q
            v-if="l.commentaire && l.decision === 'accord'"
            class="ligne__texte"
          >{{ l.commentaire }}</q>
        </div>
      </li>
    </ul>
    <template v-if="offre.validationEtat === 'non_demandee'">
      <p class="suivi__texte">
        {{ remplies }} information{{ remplies > 1 ? 's' : '' }} sur {{ socle.length }}
      </p>
      <LienInfo
        icon="ri:shield-check-line"
        :label="socleComplet(offre) ? 'Voir la demande' : 'Voir ce qui manque'"
        @click="emit('demander')"
      />
    </template>
    <template v-else-if="offre.validationEtat === 'en_attente' && demandeur">
      <p class="suivi__aide">
        Seuls les valideurs peuvent modifier l'offre pendant l'attente.
      </p>
      <LienInfo
        icon="ri:arrow-go-back-line"
        label="Retirer ma demande"
        @click="retirer"
      />
    </template>
  </section>
</template>

<style scoped lang="scss">
.suivi {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
  padding-inline: var(--csp-space-3);
  font-size: var(--csp-font-size-sm);

  @media (width <= 64rem) {
    padding-inline: 0;
  }
}

.suivi__titre {
  margin: 0;
  font-size: var(--csp-font-size-xs);
  font-weight: var(--csp-font-weight-regular);
  line-height: 1.3;
  color: var(--text-mention-grey);
}

.suivi__texte {
  margin: 0;
}

.suivi__aide {
  margin: 0 0 var(--csp-space-1);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.suivi__lignes {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: var(--csp-space-1) 0 var(--csp-space-2);
  padding: 0;
  list-style: none;
}

.ligne {
  display: flex;
  gap: var(--csp-space-2);
}

.ligne__icone {
  flex-shrink: 0;
  margin-top: 1px;
  color: var(--text-mention-grey);

  .ligne--ok & {
    color: var(--text-default-success);
  }

  .ligne--refus & {
    color: var(--text-default-error);
  }
}

.ligne__nom,
.ligne__texte {
  margin: 0;
  line-height: 1.4;
}

.ligne__texte {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
