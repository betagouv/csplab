<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import { manquesAnnonce } from './aide'
import { useNav } from './nav'
import { db, demanderValidation, sauvegarder } from './store'

// Confirmation de la demande d'autorisation (doc PO, section 4) : le circuit de l'organisme, ce qui change pendant
// l'attente. Possible dès que le socle est rempli, que l'annonce soit complète ou non : c'est au demandeur de choisir.
const props = defineProps<{ offre: Offre }>()
const open = defineModel<boolean>('open', { default: false })
const { aller, notifier } = useNav()

// Les accords déjà donnés (après une correction) restent acquis.
const circuit = computed(() => db.organisme.groupes.map(g => ({
  ...g,
  acquis: props.offre.validations?.some(v => v.nom === g.nom && v.decision === 'accord'),
})))
const restants = computed(() => manquesAnnonce(props.offre).filter(m => m.label !== 'date de fin de publication').length)

function confirmer() {
  demanderValidation(props.offre)
  sauvegarder()
  open.value = false
  notifier('Autorisation demandée. Les valideurs sont prévenus.')
  aller({ nom: 'offre', id: props.offre.id })
}
</script>

<template>
  <CspDialog
    v-model:open="open"
    title="Demander l'autorisation de recrutement"
    size="md"
  >
    <div class="demande">
      <p>La demande part en même temps aux valideurs de chaque autorisation. L'accord d'un seul valideur suffit pour chacune.</p>
      <ul class="circuit">
        <li
          v-for="g in circuit"
          :key="g.nom"
        >
          <strong>{{ g.nom }}</strong> · {{ g.valideurs.join(', ') }}
          <span
            v-if="g.acquis"
            class="acquis"
          >Accord déjà donné</span>
        </li>
      </ul>
      <p>
        Pendant l'attente, seuls les valideurs peuvent modifier l'offre. Vous pourrez retirer votre demande à tout moment.
      </p>
      <p
        v-if="restants"
        class="note"
      >
        L'annonce n'est pas encore complète ({{ restants }} champ{{ restants > 1 ? 's' : '' }} obligatoire{{ restants > 1 ? 's' : '' }} pour publier) :
        vous pourrez la compléter une fois le recrutement autorisé.
      </p>
    </div>
    <template #footer>
      <CspButton
        label="Annuler"
        variant="secondary"
        @click="open = false"
      />
      <CspButton
        label="Demander l'autorisation"
        icon="ri:send-plane-line"
        is-icon-left
        @click="confirmer"
      />
    </template>
  </CspDialog>
</template>

<style scoped lang="scss">
.demande {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);

  p {
    margin: 0;
  }
}

.circuit {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4);
  background: var(--background-alt-grey);
  list-style: none;
  font-size: var(--csp-font-size-sm);
}

.acquis {
  margin-left: var(--csp-space-2);
  font-size: var(--csp-font-size-xs);
  color: var(--text-default-success);
}

.note {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
