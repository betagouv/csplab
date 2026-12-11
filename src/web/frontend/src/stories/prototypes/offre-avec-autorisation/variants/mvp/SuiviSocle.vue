<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { champsSocle } from './aide'
import { ETAPES_OFFRE } from './etapes'

// Variante 1 « sur place » (Alice, 11/12/2026) : au-dessus de la liste des étapes, où en est la demande d'autorisation. Tant
// qu'elle n'est pas faite : les champs du socle remplis, ceux qui manquent (un clic mène à leur étape), et le bouton
// pour demander l'autorisation dès que le socle est complet. Ensuite : l'état de l'autorisation.
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ aller: [partie: PartieOffre], demander: [] }>()

const socle = computed(() => champsSocle(props.offre))
const remplis = computed(() => socle.value.filter(c => c.ok).length)
const complet = computed(() => remplis.value === socle.value.length)
const manquants = computed(() => socle.value.filter(c => !c.ok).map(c => ({ ...c, etape: ETAPES_OFFRE.find(e => e.id === c.partie)?.titre ?? '' })))
const accords = computed(() => (props.offre.validations ?? []).filter(v => v.decision === 'accord').length)
</script>

<template>
  <section
    class="suivi"
    aria-labelledby="suivi-socle-titre"
  >
    <p
      id="suivi-socle-titre"
      class="suivi__titre"
    >
      <CspIcon
        name="ri:shield-check-line"
        :size="16"
      />
      Demande d'autorisation
    </p>

    <template v-if="offre.validationEtat === 'non_demandee'">
      <p
        v-if="offre.correction"
        class="suivi__correction"
      >
        Correction demandée par {{ offre.correction.par }} ({{ offre.correction.nom }})
      </p>
      <p class="suivi__compte">
        {{ remplis }} / {{ socle.length }} champs remplis
      </p>
      <div
        class="barre"
        role="progressbar"
        :aria-valuenow="remplis"
        :aria-valuemax="socle.length"
        aria-label="Champs de la demande remplis"
      >
        <span :style="{ width: `${(remplis / socle.length) * 100}%` }" />
      </div>
      <ul
        v-if="manquants.length"
        class="manquants"
      >
        <li
          v-for="m in manquants"
          :key="m.label"
        >
          <button
            type="button"
            class="manquant"
            @click="emit('aller', m.partie)"
          >
            {{ m.label }}
            <span class="manquant__etape">{{ m.etape }}</span>
          </button>
        </li>
      </ul>
      <p
        v-else
        class="suivi__ok"
      >
        <CspIcon
          name="ri:checkbox-circle-fill"
          :size="16"
        />
        Vous pouvez demander l'autorisation, ou finir l'annonce d'abord.
      </p>
      <CspButton
        label="Demander l'autorisation"
        size="sm"
        :variant="complet ? 'primary' : 'secondary'"
        :disabled="!complet"
        @click="emit('demander')"
      />
    </template>

    <p
      v-else-if="offre.validationEtat === 'en_attente'"
      class="suivi__etat"
    >
      En attente · {{ accords }} / {{ offre.validations?.length ?? 0 }} autorisations
    </p>
    <p
      v-else-if="offre.validationEtat === 'validee'"
      class="suivi__etat suivi__etat--ok"
    >
      <CspIcon
        name="ri:checkbox-circle-fill"
        :size="16"
      />
      Recrutement autorisé
    </p>
    <p
      v-else
      class="suivi__etat suivi__etat--erreur"
    >
      Recrutement refusé
    </p>
  </section>
</template>

<style scoped lang="scss">
.suivi {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  padding: var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
}

.suivi__titre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin: 0;
  font-weight: 700;
  font-size: var(--csp-font-size-sm);
  color: var(--text-title-grey);
}

.suivi__compte,
.suivi__etat,
.suivi__ok,
.suivi__correction {
  display: flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.suivi__ok,
.suivi__etat--ok {
  color: var(--text-default-success);
}

.suivi__correction,
.suivi__etat--erreur {
  color: var(--text-default-error);
}

.barre {
  height: 4px;
  background: var(--background-contrast-grey);

  span {
    display: block;
    height: 100%;
    background: var(--background-action-high-blue-france);
  }
}

.manquants {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;
}

.manquant {
  display: flex;
  flex-direction: column;
  width: 100%;
  padding: var(--csp-space-1) 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
  text-align: left;
  text-decoration: underline;
  cursor: pointer;

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.manquant__etape {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
  text-decoration: none;
}
</style>
