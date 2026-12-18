<script setup lang="ts">
import type { Offre } from './store'
import { computed, nextTick, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import ChampSimple from './ChampSimple.vue'
import { useDemande } from './demande'
import { useNav } from './nav'
import { compte, repondre, sauvegarder, SOCLE } from './store'

// Réponse d'un valideur (doc PO, section 4) : autoriser, demander une correction ou refuser. Une correction se fait champ
// par champ, chacun avec son commentaire (Alice, 16/12/2026).
const props = withDefaults(defineProps<{ offre: Offre, inlineReferences?: boolean }>(), { inlineReferences: false })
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
// Champs à corriger, ajoutés un par un (Alice, 16/12/2026) : on choisit le champ, puis on écrit ce qu'il faut corriger.
interface Ligne { id: number, cle?: string, texte: string }
let dernier = 0
const nouvelle = (): Ligne => ({ id: ++dernier, cle: undefined, texte: '' })
const lignes = ref<Ligne[]>([])
const options = computed(() => champs.value.map(c => ({ value: SOCLE.find(s => s.label === c.label)!.cle as string, label: c.label, valeur: c.valeur })))
const choisis = computed(() => lignes.value.filter(l => l.cle))
// Un champ déjà choisi n'est plus proposé dans les autres listes.
const optionsDe = (l: Ligne) => options.value.filter(c => c.value === l.cle || !choisis.value.some(x => x.cle === c.value))
const valeurDe = (l: Ligne) => options.value.find(c => c.value === l.cle)?.valeur
const sansTexte = (l: Ligne) => controle.value && Boolean(l.cle) && !l.texte.trim()
const sansChamp = computed(() => controle.value && reponse.value === 'correction' && !choisis.value.length && !commentaire.value.trim())
const sansMotif = computed(() => controle.value && reponse.value === 'refus' && !commentaire.value.trim())

async function montrer(id: string) {
  await nextTick()
  const e = document.getElementById(id)
  e?.scrollIntoView({ block: 'nearest' })
  e?.focus()
}
function ajouter() {
  const l = nouvelle()
  lignes.value.push(l)
  void montrer(`correction-champ-${l.id}`)
}
function retirer(l: Ligne) {
  lignes.value = lignes.value.filter(x => x.id !== l.id)
  void montrer('correction-ajouter')
}
function ouvrir(r: Reponse) {
  reponse.value = r
  commentaire.value = ''
  controle.value = false
  lignes.value = [nouvelle()]
}
function confirmer() {
  const r = reponse.value!
  controle.value = true
  if (sansChamp.value || sansMotif.value || (r === 'correction' && choisis.value.some(sansTexte))) {
    return
  }
  const nom = o.value.validations![indice.value]!.nom
  repondre(o.value, indice.value, r, compte.nom, commentaire.value.trim() || undefined, r === 'correction' ? Object.fromEntries(choisis.value.map(l => [l.cle!, l.texte.trim()])) : {})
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
      <template v-if="inlineReferences">
        {{ references === 3 ? 'Références du poste renseignées (3 / 3).' : `Références du poste : ${references} / 3 renseignées.` }}
      </template>
      <template v-else>
        {{ references === 3 ? 'Références du poste remplies.' : `Références du poste à remplir par les valideurs : ${references} / 3 (code poste, groupe RIFSEEP, cycle de travail).` }}
        <button
          type="button"
          class="lien"
          @click="emit('references')"
        >
          {{ references === 3 ? 'Les revoir' : 'Les remplir' }}
        </button>
      </template>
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
      :size="reponse === 'correction' ? 'lg' : 'md'"
      @update:open="(v: boolean) => !v && (reponse = null)"
    >
      <p class="texte">
        {{ reponse === 'accord'
          ? (references < 3 ? 'Les références du poste ne sont pas toutes remplies. Vous pouvez autoriser quand même.' : 'Votre accord vaut pour l\'autorisation de votre service.')
          : reponse === 'correction'
            ? 'L\'offre revient au demandeur. Les accords déjà donnés restent acquis.'
            : 'Le refus est définitif : l\'offre ne pourra plus être modifiée. Pour relancer, le demandeur devra la dupliquer.' }}
      </p>
      <div
        v-if="reponse === 'correction'"
        class="corrections"
      >
        <div
          v-for="(l, i) in lignes"
          :key="l.id"
          class="correction"
          role="group"
          :aria-label="`Correction ${i + 1}`"
        >
          <div class="correction__tete">
            <CspSelect
              :id="`correction-champ-${l.id}`"
              v-model="l.cle"
              class="correction__choix"
              label="Champ à corriger"
              placeholder="Choisir un champ"
              :options="optionsDe(l)"
              :error="sansChamp && i === 0"
              :error-message="sansChamp && i === 0 ? 'Choisissez un champ à corriger ou écrivez un commentaire général.' : undefined"
            />
            <CspButton
              class="correction__retirer"
              label="Retirer"
              variant="tertiary-no-outline"
              size="md"
              icon="ri:delete-bin-line"
              is-icon-left
              :aria-label="`Retirer la correction ${i + 1}`"
              @click="retirer(l)"
            />
          </div>
          <template v-if="l.cle">
            <p class="correction__valeur">
              Valeur actuelle : {{ valeurDe(l) }}
            </p>
            <ChampSimple
              label="Commentaire"
              hint="Ce qu'il faut corriger"
              :for-id="`correction-texte-${l.id}`"
              :erreur="sansTexte(l) ? 'Indiquez ce qu\'il faut corriger.' : undefined"
            >
              <CspTextarea
                :id="`correction-texte-${l.id}`"
                v-model="l.texte"
                :rows="2"
                :aria-invalid="sansTexte(l) || undefined"
              />
            </ChampSimple>
          </template>
        </div>
        <p
          v-if="sansChamp && !lignes.length"
          class="corrections__erreur"
        >
          Ajoutez un champ à corriger ou écrivez un commentaire général.
        </p>
        <div v-if="lignes.length < options.length">
          <CspButton
            id="correction-ajouter"
            label="Ajouter un champ à corriger"
            variant="secondary"
            size="sm"
            icon="ri:add-line"
            is-icon-left
            @click="ajouter"
          />
        </div>
      </div>
      <!-- « Facultatif » en indication sous le titre du champ, jamais dans le titre (Alice, 16/12/2026) -->
      <ChampSimple
        :label="reponse === 'correction' ? 'Commentaire général' : 'Commentaire'"
        :hint="reponse === 'refus' ? undefined : 'Facultatif'"
        :obligatoire="reponse === 'refus'"
        for-id="reponse-commentaire"
        :erreur="sansMotif ? 'Le commentaire est obligatoire.' : undefined"
      >
        <CspTextarea
          id="reponse-commentaire"
          v-model="commentaire"
          :rows="3"
          :aria-invalid="sansMotif || undefined"
        />
      </ChampSimple>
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

.corrections {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  margin-bottom: var(--csp-space-5);
  padding-bottom: var(--csp-space-5);
  border-bottom: 1px solid var(--border-default-grey);
}

.corrections__erreur {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-error);
}

.correction {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  padding: var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
}

.correction__tete {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--csp-space-4);
}

.correction__choix {
  flex: 1;
  max-width: 24rem;
}

.correction__retirer {
  margin: calc(-1 * var(--csp-space-2)) calc(-1 * var(--csp-space-3)) 0 0;
}

.correction__valeur {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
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
