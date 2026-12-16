<script setup lang="ts">
import type { Offre } from './store'
import { computed, reactive, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { useDemande } from './demande'
import { useNav } from './nav'
import { compte, repondre, sauvegarder, SOCLE } from './store'

// Réponse d'un valideur (doc PO, section 4) : autoriser, demander une correction ou refuser. Une correction se fait champ
// par champ, chacun avec son commentaire (Alice, 16/12/2026).
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ references: [] }>()
const { notifier } = useNav()
const o = computed(() => props.offre)
const { champs } = useDemande(o)
const indice = computed(() => (o.value.validations ?? []).findIndex(v => v.decision === 'attente' && v.valideurs.includes(compte.nom)))
const references = computed(() => [o.value.codePoste, o.value.groupeRifseep, o.value.cycleTravail].filter(Boolean).length)

type Reponse = 'accord' | 'correction' | 'refus'
const reponse = ref<Reponse | null>(null)
const commentaire = ref('')
const controle = ref(false)
const TITRES = { accord: 'Autoriser le recrutement', correction: 'Demander une correction', refus: 'Refuser le recrutement' }
// Champs cochés et ce qu'il faut y corriger.
const coches = reactive<Record<string, boolean>>({})
const textes = reactive<Record<string, string>>({})
const options = computed(() => champs.value.map(c => ({ cle: SOCLE.find(s => s.label === c.label)!.cle as string, label: c.label, valeur: c.valeur })))
const choisis = computed(() => options.value.filter(c => coches[c.cle]))
const sansTexte = (cle: string) => controle.value && !textes[cle]?.trim()
const erreur = computed(() => controle.value && !commentaire.value.trim() && (reponse.value === 'refus' || (reponse.value === 'correction' && !choisis.value.length)))

function ouvrir(r: Reponse) {
  reponse.value = r
  commentaire.value = ''
  controle.value = false
  for (const c of options.value) {
    coches[c.cle] = false
    textes[c.cle] = ''
  }
}
function confirmer() {
  const r = reponse.value!
  controle.value = true
  if (erreur.value || (r === 'correction' && choisis.value.some(c => sansTexte(c.cle)))) {
    return
  }
  const nom = o.value.validations![indice.value]!.nom
  repondre(o.value, indice.value, r, compte.nom, commentaire.value.trim() || undefined, r === 'correction' ? Object.fromEntries(choisis.value.map(c => [c.cle, textes[c.cle]!.trim()])) : {})
  sauvegarder()
  reponse.value = null
  notifier({
    accord: o.value.validationEtat === 'validee' ? 'Recrutement autorisé : tous les services ont donné leur accord.' : `Accord du ${nom} enregistré. L'offre attend les autres services.`,
    correction: 'Correction demandée : l\'offre est revenue au demandeur.',
    refus: 'Recrutement refusé. Le demandeur est prévenu.',
  }[r])
}
</script>

<template>
  <div class="reponse">
    <p class="aide">
      {{ references === 3 ? 'Références du poste remplies.' : `Références du poste à remplir par les valideurs : ${references} / 3 (code poste, groupe RIFSEEP, cycle de travail).` }}
      <button
        type="button"
        class="lien"
        @click="emit('references')"
      >
        {{ references === 3 ? 'Les revoir' : 'Les remplir' }}
      </button>
    </p>
    <div class="actions">
      <CspButton
        label="Autoriser"
        icon="ri:check-line"
        is-icon-left
        @click="ouvrir('accord')"
      />
      <CspButton
        label="Demander une correction"
        variant="secondary"
        @click="ouvrir('correction')"
      />
      <CspButton
        label="Refuser"
        variant="tertiary"
        @click="ouvrir('refus')"
      />
    </div>

    <CspDialog
      :open="reponse !== null"
      :title="reponse ? TITRES[reponse] : ''"
      size="md"
      @update:open="(v: boolean) => !v && (reponse = null)"
    >
      <p class="texte">
        {{ reponse === 'accord'
          ? (references < 3 ? 'Les références du poste ne sont pas toutes remplies. Vous pouvez autoriser quand même.' : 'Votre accord vaut pour l\'autorisation de votre service.')
          : reponse === 'correction'
            ? 'L\'offre revient au demandeur. Les accords déjà donnés restent acquis.'
            : 'Le refus est définitif : l\'offre ne pourra plus être modifiée. Pour relancer, le demandeur devra la dupliquer.' }}
      </p>
      <fieldset
        v-if="reponse === 'correction'"
        class="champs"
      >
        <legend>Quels champs faut-il corriger ?</legend>
        <div
          v-for="c in options"
          :key="c.cle"
          class="champ-correction"
        >
          <CspCheckbox
            v-model="coches[c.cle]"
            :label="`${c.label} : ${c.valeur}`"
          />
          <div
            v-if="coches[c.cle]"
            class="champ-correction__texte"
          >
            <CspTextarea
              v-model="textes[c.cle]"
              :label="`Que faut-il corriger ? (${c.label.toLowerCase()})`"
              :rows="2"
              :error="sansTexte(c.cle)"
              :error-message="sansTexte(c.cle) ? 'Indiquez ce qu\'il faut corriger.' : undefined"
            />
          </div>
        </div>
      </fieldset>
      <CspTextarea
        v-model="commentaire"
        :label="reponse === 'refus' || (reponse === 'correction' && !choisis.length) ? 'Commentaire' : 'Commentaire général (facultatif)'"
        :rows="3"
        :error="erreur"
        :error-message="erreur ? (reponse === 'correction' ? 'Cochez un champ à corriger ou écrivez un commentaire.' : 'Le commentaire est obligatoire.') : undefined"
      />
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="reponse = null"
        />
        <CspButton
          :label="reponse === 'accord' ? 'Autoriser' : reponse === 'correction' ? 'Demander la correction' : 'Refuser le recrutement'"
          @click="confirmer"
        />
      </template>
    </CspDialog>
  </div>
</template>

<style scoped lang="scss">
.reponse {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.aide,
.texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
}

.aide {
  color: var(--text-mention-grey);
}

.texte {
  margin-bottom: var(--csp-space-4);
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-3);
}

.champs {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0 0 var(--csp-space-5);
  padding: 0;
  border: 0;

  legend {
    margin-bottom: var(--csp-space-2);
    padding: 0;
    font-weight: 700;
    font-size: var(--csp-font-size-sm);
  }
}

.champ-correction__texte {
  margin: var(--csp-space-2) 0 var(--csp-space-2) var(--csp-space-8);
}

.lien {
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}
</style>
