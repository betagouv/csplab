<script setup lang="ts">
import type { GroupeOffre, PartieOffre } from './etapes'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import { champsObligatoires } from './aide'
import ApercuCandidat from './ApercuCandidat.vue'
import BlocEtape from './BlocEtape.vue'
import ChampDate from './ChampDate.vue'
import { dupliquer } from './dupliquer'
import { ETAPES_OFFRE, groupeDe, GROUPES } from './etapes'
import { useNav } from './nav'
import NavEtapes from './NavEtapes.vue'
import PageAts from './PageAts.vue'
import { activite, candidatures } from './recrutement'
import { aujourdhui, CANAUX_DIFFUSION, dateLongue, db, heure, journal, joursRestants, le, noterModification, plusJours, prolonger, retirer, sauvegarder, UTILISATEUR } from './store'
import { etatPreparation } from './suivi'

// Page d'une offre, hors création (retour Alice du 25/11/2026), structurée comme un profil Malt : l'en-tête, le bloc
// des champs qui restent à remplir, puis des onglets (revue UI, 27/11/2026) : les trois parties de la création
// (Annonce, Formulaire de candidature, Diffusion) et l'Activité. Un bloc par étape. Chaque bloc se modifie à part, avec le crayon.
// En préparation → En ligne → En pause (date de fin ou mise en pause) → En ligne (remise en ligne). Publier, prolonger et mettre en pause
// demandent le droit « Publier ».
const props = defineProps<{ id: string, section?: string }>()
const { aller, notifier } = useNav()
const o = computed(() => db.offres.find(x => x.id === props.id)!)

const ETATS = {
  brouillon: { label: 'En préparation', type: 'new' as const },
  publiee: { label: 'En ligne', type: 'success' as const },
  retiree: { label: 'En pause', type: 'warning' as const },
  archivee: { label: 'Archivée', type: 'info' as const },
}
// En préparation : « Brouillon » ou « Prête à publier » selon les champs obligatoires (Alice, 30/11/2026).
const etat = computed(() => (o.value.etat === 'brouillon' ? { label: etatPreparation(o.value), type: 'new' as const } : ETATS[o.value.etat]))
const peutPublier = computed(() => Boolean(db.organisme.agents.find(a => a.nom === UTILISATEUR)?.publier))
const modifiable = computed(() => o.value.etat !== 'archivee')
// Offre gérée hors ATS (téléversée) : en lecture seule, sauf la diffusion (retour PO, 27/11/2026).
const horsAts = computed(() => o.value.modeCandidature !== 'ats')
const modifiableBloc = (partie: PartieOffre) => modifiable.value && (!horsAts.value || partie === 'diffusion')
const restants = computed(() => (o.value.dateFin ? joursRestants(o.value.dateFin) : 0))
const enLigne = computed(() => o.value.etat === 'publiee' || o.value.etat === 'retiree')
// Offre téléversée ou « Diffuser uniquement » : pas de recrutement dans l'ATS (revue UI, 27/11/2026).
const avecRecrutement = computed(() => enLigne.value && o.value.modeCandidature === 'ats')

const enregistre = ref(heure())
watch(() => JSON.stringify(o.value), () => {
  sauvegarder()
  enregistre.value = heure()
})

const nature = computed(() => (o.value.ouvertA.length === 2 ? 'Fonctionnaires et contractuels' : o.value.ouvertA[0] === 'contractuel' ? 'Contractuels' : o.value.ouvertA[0] === 'titulaire' ? 'Fonctionnaires' : ''))
const meta = computed(() => [
  { icon: 'ri:map-pin-2-line', srLabel: 'Lieu', label: o.value.sansLieuFixe ? 'Pas de lieu fixe' : o.value.lieu || 'Lieu à préciser' },
  ...(o.value.categorie ? [{ icon: 'ri:price-tag-3-line', srLabel: 'Catégorie', label: `Catégorie ${o.value.categorie}` }] : []),
  ...(nature.value ? [{ icon: 'ri:user-line', srLabel: 'Nature de l\'emploi', label: nature.value }] : []),
  ...(o.value.nbPostes ? [{ icon: 'ri:group-line', srLabel: 'Postes', label: `${o.value.nbPostes} poste${Number(o.value.nbPostes) > 1 ? 's' : ''}` }] : []),
  o.value.etat === 'publiee'
    ? { icon: 'ri:calendar-line', srLabel: 'Publication', label: `En ligne jusqu'au ${dateLongue(o.value.dateFin)}` }
    : o.value.etat === 'retiree'
      ? { icon: 'ri:calendar-line', srLabel: 'Publication', label: `En pause ${le(o.value.retireeLe)}` }
      : { icon: 'ri:calendar-line', srLabel: 'Création', label: `Créée ${le(o.value.creeLe)}` },
])

// --- Champs obligatoires qui restent à remplir : avancement par étape à gauche, pour une offre en préparation ---
const champs = computed(() => champsObligatoires(o.value))
const reste = computed(() => champs.value.filter(c => !c.ok).length)
function choisirEtape(partie: PartieOffre) {
  const manque = champs.value.some(c => c.partie === partie && !c.ok)
  void allerBloc(partie, modifiable.value && manque)
}

// --- Onglets (revue UI équipe, 27/11/2026) : les trois parties de la création, puis l'activité. Remplacent « Accéder à ». ---
type Onglet = GroupeOffre | 'activite'
const onglet = ref<Onglet>('annonce')
// Sommaire des étapes à gauche, dans l'onglet « Annonce » seulement (les autres parties sont facultatives) : pour toute
// offre, pas seulement en préparation (Alice, 30/11/2026). Un clic fait défiler jusqu'au bloc.
const avecEtapes = computed(() => onglet.value === 'annonce')
// Étape surlignée : le bloc en modification, sinon celui qu'on lit (en haut de l'écran).
const visible = ref<PartieOffre>('poste')
let observateur: IntersectionObserver | undefined
function observer() {
  observateur?.disconnect()
  observateur = new IntersectionObserver((entrees) => {
    const e = entrees.find(x => x.isIntersecting)
    if (e) {
      visible.value = e.target.id.replace('bloc-', '') as PartieOffre
    }
  }, { rootMargin: '-15% 0px -70% 0px' })
  document.querySelectorAll('[id^="bloc-"]').forEach(b => observateur!.observe(b))
}
watch(onglet, () => nextTick(observer))
onMounted(observer)
onBeforeUnmount(() => observateur?.disconnect())
const LIBELLES_ONGLET: Record<GroupeOffre, string> = { annonce: 'Annonce', candidature: 'Formulaire de candidature', diffusion: 'Multidiffusion' }
const onglets = computed<CspTabItem<Onglet>[]>(() => [
  ...GROUPES.map(g => ({ value: g.id, label: LIBELLES_ONGLET[g.id], icon: g.icone })),
  { value: 'activite', label: 'Activité', icon: 'ri:history-line' },
])
const groupeActif = computed(() => GROUPES.find(g => g.id === onglet.value))
// Historique d'activité, le plus récent d'abord.
const activites = computed(() => [...o.value.historique].reverse())
// Icône selon le type d'événement, comme dans l'historique d'une candidature (icônes du kit).
function iconeActivite(texte: string): string {
  const t = texte.toLowerCase()
  return t.includes('téléversée')
    ? 'ri:upload-2-line'
    : t.includes('créée') || t.includes('duplication')
      ? 'ri:file-add-line'
      : t.includes('remise en ligne')
        ? 'ri:play-circle-line'
        : t.includes('publiée') || t.includes('publication')
          ? 'ri:send-plane-line'
          : t.includes('pause') || t.includes('retrait') || t.includes('retirée') || t.includes('arrêtée')
            ? 'ri:stop-circle-line'
            : t.includes('prolong')
              ? 'ri:calendar-line'
              : t.includes('archivée')
                ? 'ri:archive-line'
                : t.includes('modifié')
                  ? 'ri:edit-line'
                  : 'ri:history-line'
}
// « Aujourd'hui », « Hier », « Il y a 3 jours » ; la date complète au survol.
function ilYaActivite(date: string): string {
  const r = activite(date)
  return r.charAt(0).toLowerCase() + r.slice(1)
}

// --- Blocs : un seul en modification à la fois ---
const edition = ref<PartieOffre | null>(null)
const verrouCandidature = computed(() => (o.value.etat === 'brouillon' ? undefined : 'Verrouillé : des candidats ont déjà postulé'))
async function allerBloc(partie: PartieOffre, modifier = false) {
  onglet.value = groupeDe(partie).id
  if (modifier) {
    edition.value = partie
  }
  await nextTick()
  document.getElementById(`bloc-${partie}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
function enregistreBloc(titre: string, champsModifies: string[]) {
  // Offre en ligne : un site ajouté dans « Diffusion » est publié tout de suite.
  const nouveaux: string[] = []
  if (o.value.etat === 'publiee') {
    for (const id of o.value.canaux.filter(c => !o.value.publications[c])) {
      o.value.publications[id] = { etat: 'publiee', debut: dateLongue(aujourdhui()), fin: o.value.dateFin }
      nouveaux.push(CANAUX_DIFFUSION.find(c => c.id === id)?.nom ?? id)
    }
  }
  if (!nouveaux.length && champsModifies.length) {
    noterModification(o.value, titre, champsModifies)
  }
  if (nouveaux.length) {
    journal(o.value, `Offre publiée sur ${nouveaux.join(', ')}`)
    notifier(`Offre publiée sur ${nouveaux.join(', ')}.`)
    return
  }
  notifier(o.value.etat === 'publiee' ? `« ${titre} » enregistré : la modification est en ligne.` : `« ${titre} » enregistré.`)
}
// Depuis la liste, « Compléter » peut viser une étape.
if (props.section && ETAPES_OFFRE.some(e => e.id === props.section)) {
  void allerBloc(props.section as PartieOffre, true)
}

const apercu = ref(false)
const retrait = ref(false)
const menu = computed(() => [
  {
    items: [
      ...(avecRecrutement.value ? [{ label: 'Voir le recrutement', icon: 'ri:team-line', onSelect: () => aller({ nom: 'recrutement', id: o.value.id }) }] : []),
      ...(horsAts.value ? [] : [{ label: 'Dupliquer l’offre', icon: 'ri:file-copy-2-line', onSelect: () => dupliquer(o.value, { aller, notifier }) }]),
      { label: 'Activité', icon: 'ri:history-line', onSelect: () => (onglet.value = 'activite') },
    ],
  },
  ...(o.value.etat === 'publiee' && peutPublier.value && !horsAts.value
    ? [{ items: [{ label: 'Mettre en pause', icon: 'ri:stop-circle-line', onSelect: () => (retrait.value = true) }] }]
    : []),
])
// Le rappel « offre en ligne » est affiché près des boutons du bloc modifié (BlocEtape), plus en bandeau (Alice, 26/11/2026).
const bandeaux = computed<string[]>(() => [])

// --- Prolonger (publiée ou dépubliée) ---
const prolongation = ref(false)
const nouvelleFin = ref('')
const erreurFin = ref('')
// Une offre en pause n'est pas forcément à prolonger (Alice, 25/11/2026) : on la remet en ligne, en gardant
// sa date de fin si elle n'est pas passée.
const pause = computed(() => o.value.etat === 'retiree')
const finPassee = computed(() => !o.value.dateFin || o.value.dateFin <= aujourdhui())
function ouvrirProlongation() {
  const base = o.value.dateFin && o.value.dateFin > aujourdhui() ? o.value.dateFin : aujourdhui()
  nouvelleFin.value = pause.value && !finPassee.value ? o.value.dateFin : plusJours(base, 15)
  erreurFin.value = ''
  prolongation.value = true
}
// Depuis la liste : « Remettre en ligne » et « Prolonger » ouvrent directement la fenêtre.
if ((props.section === 'remettre' && o.value.etat === 'retiree') || (props.section === 'prolonger' && o.value.etat === 'publiee')) {
  ouvrirProlongation()
}
function confirmerProlongation() {
  if (!nouvelleFin.value || nouvelleFin.value <= aujourdhui()) {
    erreurFin.value = 'La nouvelle date de fin doit être après aujourd\'hui.'
    return
  }
  const remise = o.value.etat === 'retiree'
  prolonger(o.value, nouvelleFin.value)
  prolongation.value = false
  notifier(remise ? `Offre remise en ligne jusqu'au ${dateLongue(nouvelleFin.value)}. Elle peut de nouveau recevoir des candidatures.` : `Publication prolongée jusqu'au ${dateLongue(nouvelleFin.value)}.`)
}

// --- Mettre en pause (en ligne → en pause) ---
function confirmerRetrait() {
  retirer(o.value, 'pause')
  retrait.value = false
  notifier('Offre mise en pause. Le recrutement continue : les candidatures reçues restent à traiter.')
}
</script>

<template>
  <PageAts
    v-model:onglet="onglet"
    actif="offres"
    largeur="full"
    :titre="o.titre || 'Offre sans titre'"
    :fil="[{ label: 'Mes offres d\'emploi', to: '/offres' }, { label: o.titre || o.id }]"
    :retour="{ to: '/offres', label: 'Retour à mes offres d\'emploi' }"
    :bandeaux="bandeaux"
    :onglets="onglets"
  >
    <template #meta>
      <div class="meta">
        <CspBadge
          :label="etat.label"
          :type="etat.type"
          size="sm"
        />
        <span class="meta__ref">{{ o.id }}</span>
        <CspMetaList :items="meta" />
        <span
          v-if="o.origineContenu === 'televersement' || (enLigne && !avecRecrutement)"
          class="meta__ref"
        >{{ o.origineContenu === 'televersement' ? 'Offre téléversée · ' : '' }}Candidatures gérées hors ATS</span>
        <button
          v-if="avecRecrutement"
          type="button"
          class="lien"
          @click="aller({ nom: 'recrutement', id: o.id })"
        >
          {{ candidatures(o).total }} candidature{{ candidatures(o).total > 1 ? 's' : '' }}
        </button>
      </div>
    </template>
    <template #actions>
      <span class="save">Enregistré à {{ enregistre }}</span>
      <CspButton
        icon="ri:eye-line"
        variant="tertiary-no-outline"
        size="sm"
        aria-label="Aperçu candidat"
        title="Aperçu candidat"
        @click="apercu = true"
      />
      <CspDropdownMenu
        :sections="menu"
        side="bottom"
        align="end"
      >
        <template #trigger>
          <CspButton
            icon="ri:more-fill"
            variant="tertiary-no-outline"
            size="sm"
            aria-label="Actions sur l’offre"
          />
        </template>
      </CspDropdownMenu>
      <template v-if="peutPublier">
        <CspButton
          v-if="o.etat === 'brouillon'"
          label="Publier"
          size="sm"
          icon="ri:send-plane-line"
          is-icon-left
          :disabled="Boolean(reste)"
          :title="reste ? `Encore ${reste} champ${reste > 1 ? 's' : ''} obligatoire${reste > 1 ? 's' : ''} à remplir` : undefined"
          @click="aller({ nom: 'publier', id: o.id })"
        />
        <CspButton
          v-else-if="enLigne && !horsAts"
          :label="pause ? 'Remettre en ligne' : 'Prolonger'"
          size="sm"
          :variant="pause || restants <= 7 ? 'primary' : 'secondary'"
          :icon="pause ? 'ri:play-circle-line' : 'ri:calendar-line'"
          is-icon-left
          @click="ouvrirProlongation"
        />
      </template>
    </template>

    <template
      v-if="o.etat === 'publiee' && restants <= 7 && !horsAts"
      #avant-onglets
    >
      <div class="fond fond--haut">
        <p class="alerte">
          <CspIcon
            name="ri:time-line"
            :size="16"
          />
          L'offre se termine {{ restants <= 0 ? 'aujourd\'hui' : `dans ${restants} jour${restants > 1 ? 's' : ''}` }}.
          Prolongez-la pour continuer à recevoir des candidatures.
        </p>
      </div>
    </template>

    <!-- Offre en préparation : l'avancement par étape à gauche, comme dans le formulaire (retour PO, 27/11/2026) -->
    <!-- Seulement dans « Annonce » : les autres parties sont facultatives (Alice, 27/11/2026) -->
    <div :class="{ preparation: avecEtapes }">
      <NavEtapes
        v-if="avecEtapes"
        :offre="o"
        :active="edition ?? visible"
        groupe="annonce"
        seule="annonce"
        @choisir="choisirEtape"
      />
      <div class="fond">
        <section
          v-if="groupeActif"
          :key="groupeActif.id"
          class="partie"
        >
          <header class="partie__tete">
            <h2 class="partie__titre">
              <CspIcon
                :name="groupeActif.icone"
                :size="20"
              />
              {{ groupeActif.titre }}
            </h2>
            <p class="partie__aide">
              {{ groupeActif.aide }}
            </p>
          </header>
          <!-- Date limite de candidature, vue par les candidats : c'est la date de fin de publication (Alice, 30/11/2026) -->
          <p
            v-if="groupeActif.id === 'annonce'"
            class="limite"
          >
            <CspIcon
              name="ri:calendar-line"
              :size="16"
            />
            <span class="limite__label">Date limite de candidature :</span>
            <strong v-if="o.dateFin">{{ dateLongue(o.dateFin) }}</strong>
            <span v-else>à définir à la publication</span>
            <span class="limite__note">(date de fin de publication)</span>
          </p>
          <BlocEtape
            v-for="e in ETAPES_OFFRE.filter(x => x.groupe === groupeActif!.id)"
            :key="e.id"
            :offre="o"
            :partie="e.id"
            :modifiable="modifiableBloc(e.id)"
            :verrouille="groupeActif.id === 'candidature' ? verrouCandidature : undefined"
            :edition="edition === e.id"
            @update:edition="(v: boolean) => (edition = v ? e.id : null)"
            @enregistre="enregistreBloc"
          />
        </section>

        <!-- Historique d'activité : toutes les modifications de l'offre, et par qui (revue UI, 27/11/2026) -->
        <section
          v-else
          class="activite"
          aria-labelledby="activite-titre"
        >
          <header class="partie__tete">
            <h2
              id="activite-titre"
              class="partie__titre"
            >
              <CspIcon
                name="ri:history-line"
                :size="20"
              />
              Historique d'activité
            </h2>
            <p class="partie__aide">
              Toutes les modifications de l'offre, et qui les a faites. Le plus récent en premier.
            </p>
          </header>
          <!-- Même présentation que l'historique d'une candidature dans l'app (CandidatureActivitesList, 30/11/2026) -->
          <h3 class="historique__titre">
            {{ activites.length }} activité{{ activites.length > 1 ? 's récentes' : ' récente' }}
          </h3>
          <ol class="historique">
            <li
              v-for="(h, i) in activites"
              :key="i"
              class="historique__item"
            >
              <span class="historique__icone">
                <CspIcon
                  :name="iconeActivite(h.texte)"
                  :size="14"
                  aria-hidden="true"
                />
              </span>
              <div class="historique__contenu">
                <p class="historique__libelle">
                  {{ h.texte }}
                </p>
                <p class="historique__meta">
                  <span>{{ h.par ? `par ${h.par}` : 'Automatique' }}</span>
                  <time :title="h.date">{{ ilYaActivite(h.date) }}</time>
                </p>
              </div>
            </li>
          </ol>
        </section>
      </div>
    </div>

    <CspDialog
      v-model:open="prolongation"
      :title="pause ? 'Remettre l\'offre en ligne' : 'Prolonger la publication'"
      size="sm"
    >
      <p
        v-if="pause"
        class="texte"
      >
        L'offre sera de nouveau visible des candidats et pourra recevoir de nouvelles candidatures.
        {{ finPassee ? 'Sa date de fin est passée : choisissez-en une nouvelle.' : 'Vous pouvez garder sa date de fin ou la modifier.' }}
      </p>
      <ChampDate
        v-model="nouvelleFin"
        :label="pause ? 'Date de fin de publication' : 'Nouvelle date de fin'"
        hint="C'est aussi la date limite de candidature."
        :error="Boolean(erreurFin)"
        :error-message="erreurFin || undefined"
      />
      <template #footer>
        <CspButton
          label="Annuler"
          variant="secondary"
          @click="prolongation = false"
        />
        <CspButton
          :label="pause ? 'Remettre en ligne' : 'Prolonger'"
          @click="confirmerProlongation"
        />
      </template>
    </CspDialog>

    <CspDialog
      v-model:open="retrait"
      title="Mettre l'offre en pause ?"
      size="sm"
    >
      <p class="texte">
        L'offre ne sera plus visible des candidats et ne recevra plus de candidatures. Les candidatures reçues restent à traiter.
        Vous pourrez la remettre en ligne à tout moment.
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

    <CspDrawer
      :open="apercu"
      title="Aperçu candidat"
      description="Mise en page indicative."
      size="lg"
      :modal="false"
      :overlay="false"
      @update:open="(v: boolean) => (apercu = v)"
    >
      <ApercuCandidat
        :offre="o"
        :organisme="db.organisme.nom"
      />
    </CspDrawer>
  </PageAts>
</template>

<style scoped lang="scss">
.meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2) var(--csp-space-3);
}

.meta__ref {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.meta :deep(.csp-meta-list) {
  flex-wrap: wrap;
  gap: var(--csp-space-2) var(--csp-space-4);
}

.meta :deep(.csp-meta-list__item) {
  &::before,
  &::after {
    content: none;
    display: none;
  }
}

.save {
  align-self: center;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.fond {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
  max-width: 64rem;
  margin: 0 auto;
  width: 100%;
}

.alerte {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4);
  border-left: 3px solid var(--border-plain-warning);
  background: var(--background-contrast-warning);
  font-size: var(--csp-font-size-sm);
}

.preparation {
  display: grid;
  grid-template-columns: 17rem minmax(0, 1fr);
  gap: var(--csp-space-8);
  align-items: start;

  @media (width <= 64rem) {
    grid-template-columns: minmax(0, 1fr);
  }

  .fond {
    margin: 0;
  }
}

.partie {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  scroll-margin-top: 4rem;
}

.partie__tete {
  margin-top: var(--csp-space-4);
}

.partie__titre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: 1.5rem;
}

.limite {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1) var(--csp-space-2);
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);
}

.limite__label {
  color: var(--text-default-grey);
}

.limite__note {
  color: var(--text-mention-grey);
}

.partie__aide {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.lien {
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}

.texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
}

.fond--haut {
  gap: var(--csp-space-4);
}

.activite {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.historique__titre {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-mention-grey);
}

.historique {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  list-style: none;
}

.historique__item {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-3);
}

.historique__icone {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  width: 1.75rem;
  height: 1.75rem;
  border-radius: 50%;
  background-color: var(--background-alt-grey);
  color: var(--text-action-high-grey);
}

.historique__contenu {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  min-width: 0;
  padding-top: var(--csp-space-1);
}

.historique__libelle {
  margin: 0;
  font-size: var(--csp-font-size-base, 1rem);
  line-height: 1.4;
  color: var(--text-default-grey);
}

.historique__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: var(--csp-font-size-xs);
  line-height: 1.4;
  color: var(--text-mention-grey);
}
</style>
