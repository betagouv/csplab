<script setup lang="ts">
import type { Offre } from '../store'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import { dupliquer } from '../dupliquer'
import { useNav } from '../nav'
import { compte, db, peutCreer, retirer, sauvegarder } from '../store'
import { actionOffre, peutSupprimer, televersee } from '../suivi'
import SupprimerBrouillon from '../SupprimerBrouillon.vue'

// Menu « … » d'une offre. Une seule action pour arrêter la diffusion (retour PO, point 6), appelée « Mettre en pause »
// comme le statut ; une offre en pause se remet en ligne, sans forcément la prolonger (Alice, 25/11/2026).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const { aller, notifier } = useNav()

const peutPublier = computed(() => db.organisme.agents.find(a => a.nom === compte.nom)?.publier)
// Action à faire sur la ligne (Continuer, Publier, Prolonger), avant le menu (Alice, 25/11/2026).
// En pause : « Remettre en ligne » visible dans la ligne, plus seulement dans le menu (retour PO, 27/11/2026).
const hors = computed(() => televersee(props.row))
const action = computed(() => props.row.etat === 'retiree' && peutPublier.value && !hors.value
  ? { type: 'remettre', label: 'Remettre en ligne', ecran: { nom: 'offre' as const, id: props.row.id, section: 'remettre' } }
  : actionOffre(props.row, Boolean(peutPublier.value)))
// « Vérifier et publier » ouvre l'étape « Aperçu et publication » du formulaire (Alice, 10/12/2026) ; elle remplace la
// fenêtre de confirmation du 03/12 : on relit l'offre avant de la publier.
function agir() {
  if (action.value) {
    aller(action.value.ecran)
  }
}
const retrait = ref(false)
const suppression = ref(false)
function confirmerRetrait() {
  retirer(props.row, 'pause')
  sauvegarder()
  retrait.value = false
  notifier('Offre mise en pause : elle n\'est plus visible des candidats. Les candidatures reçues restent à traiter.')
}

// Offre gérée hors ATS (téléversée) : seulement la voir (en lecture seule) et la multidiffuser (retour PO, 27/11/2026).
const sections = computed(() => [{
  items: hors.value
    ? [
        { label: 'Voir l’offre', icon: 'ri:file-list-3-line', onSelect: () => aller({ nom: 'offre', id: props.row.id }) },
        { label: 'Multidiffuser', icon: 'ri:megaphone-line', onSelect: () => aller({ nom: 'offre', id: props.row.id, section: 'diffusion' }) },
      ]
    : [
        { label: 'Voir l’offre', icon: 'ri:file-list-3-line', onSelect: () => aller({ nom: 'offre', id: props.row.id }) },
        ...(peutCreer() ? [{ label: 'Dupliquer l’offre', icon: 'ri:file-copy-2-line', onSelect: () => dupliquer(props.row, { aller, notifier }) }] : []),
        ...(props.row.etat === 'publiee' && peutPublier.value
          ? [{ label: 'Mettre en pause', icon: 'ri:stop-circle-line', onSelect: () => {
              retrait.value = true
            } }]
          : []),
      ],
},
// Brouillon créé par erreur (ticket #3017) : action destructive, à part en fin de menu.
...(peutSupprimer(props.row) ? [{ items: [{ label: 'Supprimer le brouillon', icon: 'ri:delete-bin-line', destructive: true, onSelect: () => (suppression.value = true) }] }] : [])])
</script>

<template>
  <div class="actions-cell">
    <CspButton
      v-if="action"
      :label="action.label"
      size="sm"
      :variant="action.type === 'continuer' ? 'secondary' : 'primary'"
      @click.stop="agir"
    />
    <CspDropdownMenu
      :sections="sections"
      side="bottom"
      align="end"
    >
      <template #trigger>
        <CspButton
          icon="ri:more-2-fill"
          variant="tertiary-no-outline"
          size="sm"
          :aria-label="`Actions pour ${row.titre || row.id}`"
        />
      </template>
    </CspDropdownMenu>

    <CspDialog
      v-model:open="retrait"
      title="Mettre l'offre en pause ?"
      size="sm"
    >
      <p class="texte">
        L'offre « {{ row.titre }} » ne sera plus visible des candidats et ne recevra plus de candidatures.
        Les candidatures reçues restent à traiter. Vous pourrez la remettre en ligne à tout moment.
      </p>
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="retrait = false"
        />
        <CspButton
          label="Mettre en pause"
          @click="confirmerRetrait"
        />
      </template>
    </CspDialog>

    <SupprimerBrouillon
      v-model:open="suppression"
      :offre="row"
    />
  </div>
</template>

<style scoped lang="scss">
.actions-cell {
  display: flex;
  flex-wrap: nowrap;
  white-space: nowrap;
  align-items: center;
  justify-content: flex-end;
  gap: var(--csp-space-2);
}

.texte {
  margin: 0;
}

// Texte du lien aligné sur les informations.
</style>
