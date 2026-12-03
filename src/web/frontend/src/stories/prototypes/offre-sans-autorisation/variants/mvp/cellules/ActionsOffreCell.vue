<script setup lang="ts">
import type { Offre } from '../store'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import { dupliquer } from '../dupliquer'
import { useNav } from '../nav'
import { CANAUX_DIFFUSION, dateLongue, db, retirer, sauvegarder, UTILISATEUR } from '../store'
import { actionOffre, horsAts } from '../suivi'

// Menu « … » d'une offre. Une seule action pour arrêter la diffusion (retour PO, point 6), appelée « Mettre en pause »
// comme le statut ; une offre en pause se remet en ligne, sans forcément la prolonger (Alice, 25/11/2026).
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Offre }>()
const { aller, notifier } = useNav()

const peutPublier = computed(() => db.organisme.agents.find(a => a.nom === UTILISATEUR)?.publier)
// Action à faire sur la ligne (Continuer, Publier, Prolonger), avant le menu (Alice, 25/11/2026).
// En pause : « Remettre en ligne » visible dans la ligne, plus seulement dans le menu (retour PO, 27/11/2026).
const hors = computed(() => horsAts(props.row))
const action = computed(() => props.row.etat === 'retiree' && peutPublier.value && !hors.value
  ? { type: 'remettre', label: 'Remettre en ligne', ecran: { nom: 'offre' as const, id: props.row.id, section: 'remettre' } }
  : actionOffre(props.row, Boolean(peutPublier.value)))
// Publier depuis la liste demande une confirmation (Alice, 03/12/2026) : ici, on n'a pas relu l'offre avant.
const publication = ref(false)
const sites = computed(() => CANAUX_DIFFUSION.filter(c => props.row.canaux.includes(c.id)).map(c => c.nom).join(', '))
function agir() {
  if (action.value?.type === 'publier') {
    publication.value = true
  }
  else if (action.value) {
    aller(action.value.ecran)
  }
}
const retrait = ref(false)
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
        { label: 'Dupliquer l’offre', icon: 'ri:file-copy-2-line', onSelect: () => dupliquer(props.row, { aller, notifier }) },
        ...(props.row.etat === 'publiee' && peutPublier.value
          ? [{ label: 'Mettre en pause', icon: 'ri:stop-circle-line', onSelect: () => {
              retrait.value = true
            } }]
          : []),
      ],
}])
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
      v-model:open="publication"
      title="Publier l'offre ?"
      size="md"
    >
      <!-- L'offre dans un bloc, avec son lien (Alice, 03/12/2026) ; en bas, seulement les réponses à la question. -->
      <div class="publication">
        <p class="publication__titre">
          {{ row.titre }}
        </p>
        <dl class="publication__infos">
          <dt>Publiée sur</dt>
          <dd>{{ sites }}</dd>
          <dt>Jusqu'au</dt>
          <dd>{{ dateLongue(row.dateFin) }}</dd>
        </dl>
        <CspButton
          class="publication__voir"
          label="Voir l'offre"
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:arrow-right-line"
          @click="aller({ nom: 'offre', id: row.id })"
        />
      </div>
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="publication = false"
        />
        <CspButton
          label="Publier"
          @click="aller({ nom: 'publier', id: row.id })"
        />
      </template>
    </CspDialog>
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

.publication {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-3);
  padding: var(--csp-space-4);
  background: var(--background-alt-grey);
}

.publication__titre {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
  color: var(--text-title-grey);
}

.publication__infos {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: var(--csp-space-2) var(--csp-space-4);
  margin: 0;

  dt {
    color: var(--text-mention-grey);
  }

  dd {
    margin: 0;
    color: var(--text-title-grey);
  }
}

// Texte du lien aligné sur les informations.
.publication__voir {
  margin-left: -1.0625rem;
}
</style>
