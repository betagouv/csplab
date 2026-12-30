<script setup lang="ts">
import type { GroupeOffre, PartieOffre } from './etapes'
import type { ApprovalPlacement, SectionFraming } from './nav'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, inject, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import { champsObligatoires } from './aide'
import ApercuCandidat from './ApercuCandidat.vue'
import BlocEtape from './BlocEtape.vue'
import ChampDate from './ChampDate.vue'
import { allerAuChamp, useDemande } from './demande'
import { dupliquer } from './dupliquer'
import { ETAPES_OFFRE, etapesDe, groupeDe, GROUPES } from './etapes'
import GardeSocle from './GardeSocle.vue'
import HistoriqueOffre from './HistoriqueOffre.vue'
import { APPROVAL_PLACEMENT, SECTION_FRAMING, useNav, WITH_AUTHORIZATION } from './nav'
import NavEtapes from './NavEtapes.vue'
import OngletAutorisation from './OngletAutorisation.vue'
import OngletRecrutement from './OngletRecrutement.vue'
import PageAts from './PageAts.vue'
import { candidatures } from './recrutement'
import { aujourdhui, aValiderParMoi, CANAUX_DIFFUSION, compte, dateLongue, db, journal, joursRestants, le, leComplet, noterModification, peutCreer, plusJours, prolonger, retirer, sauvegarder, SITES_PARTENAIRES, titreAffiche } from './store'
import { dateHorsLigne, ecranApercu, etatPreparation, peutSupprimer, publicationTerminee, statutHorsLigne, verrouillee } from './suivi'
import SuiviAutorisation from './SuiviAutorisation.vue'
import SupprimerBrouillon from './SupprimerBrouillon.vue'

// Page d'une offre, hors création (retour Alice du 25/11/2026), structurée comme un profil Malt : l'en-tête, le bloc
// des champs qui restent à remplir, puis des onglets (revue UI, 27/11/2026) : les trois parties de la création
// (Annonce, Formulaire de candidature, Diffusion) et l'Activité. Un bloc par étape. Chaque bloc se modifie à part, avec le crayon.
// En préparation → En ligne → Hors ligne (en pause, ou publication terminée à la date de fin) → En ligne (remise en ligne). Publier, prolonger et mettre en pause
// demandent le droit « Publier ».
const props = defineProps<{ id: string, section?: string }>()
const { aller, notifier } = useNav()
const o = computed(() => db.offres.find(x => x.id === props.id)!)

const ETATS = {
  brouillon: { label: 'En préparation', type: 'new' as const },
  publiee: { label: 'En ligne', type: 'success' as const },
  archivee: { label: 'Archivée', type: 'info' as const },
}
const withAuthorization = inject(WITH_AUTHORIZATION, ref(true))
const sectionFraming = inject(SECTION_FRAMING, ref<SectionFraming>('dividers'))
const champs = computed(() => champsObligatoires(o.value))
const etat = computed(() => {
  if (o.value.etat === 'brouillon') {
    if (!withAuthorization.value) {
      return champs.value.some(c => !c.ok)
        ? { label: 'Brouillon', type: 'info' as const }
        : { label: 'Prête à publier', type: 'new' as const }
    }
    const label = etatPreparation(o.value)
    if (o.value.validationEtat === 'validee') {
      return { label, type: 'success' as const }
    }
    if (o.value.validationEtat === 'refusee') {
      return { label, type: 'error' as const }
    }
    if (o.value.correction) {
      return { label, type: 'warning' as const }
    }
    return { label, type: o.value.validationEtat === 'en_attente' ? 'new' as const : 'info' as const }
  }
  return o.value.etat === 'retiree' ? statutHorsLigne(o.value) : ETATS[o.value.etat]
})
// Offre téléversée d'un organisme hors ATS (diffusion, #2931) : lecture seule, aucune action. L'ingestion se modifie.
const offreVerrouillee = computed(() => verrouillee(o.value))
// Encadré « Offre en lecture seule » : écrire à l'équipe CSPLab (Alice, 30/12/2026).
function contacterEquipe() {
  window.location.href = 'mailto:csplab@beta.gouv.fr'
}
const peutPublier = computed(() => Boolean(db.organisme.agents.find(a => a.nom === compte.nom)?.publier))
const bloquee = computed(() => withAuthorization.value && o.value.validationEtat === 'refusee')
const modifiable = computed(() => o.value.etat !== 'archivee' && !bloquee.value && !offreVerrouillee.value && (!withAuthorization.value || peutCreer() || aValiderParMoi(o.value)))
const approvalPlacement = inject(APPROVAL_PLACEMENT, ref<ApprovalPlacement>('sidebar'))
const { aDemander, aCorriger, champs: champsDemande, remplis, complet: demandeComplete, restants: restantsAnnonce, envoyer } = useDemande(o)
const rappelAutorisation = computed(() => {
  switch (o.value.validationEtat) {
    case 'en_attente': return `Autorisation demandée ${leComplet(o.value.validationDemandeeLe)}`
    case 'validee': return `Recrutement autorisé ${leComplet(o.value.validationObtenueLe)}`
    case 'refusee': return 'Recrutement refusé'
    default: return aCorriger.value.length
      ? `Autorisation : ${aCorriger.value.length} champ${aCorriger.value.length > 1 ? 's' : ''} à corriger`
      : `Autorisation : ${remplis.value} / ${champsDemande.value.length} informations remplies`
  }
})
function allerReferences() {
  const partie = ETAPES_OFFRE.some(e => e.id === 'demande') ? 'demande' : 'cadre'
  void allerBloc(partie, true)
}
function modifiableBloc(partie: PartieOffre) {
  return partie === 'publication'
    ? o.value.etat === 'brouillon' && modifiable.value
    : modifiable.value
}
const restants = computed(() => (o.value.dateFin ? joursRestants(o.value.dateFin) : 0))
const enLigne = computed(() => o.value.etat === 'publiee' || o.value.etat === 'retiree')
// Offre téléversée ou « Diffuser uniquement » : pas de recrutement dans l'ATS (revue UI, 27/11/2026).
const avecRecrutement = computed(() => enLigne.value && o.value.modeCandidature === 'ats')

watch(() => JSON.stringify(o.value), sauvegarder)

const meta = computed(() => [
  { srLabel: 'Référence', label: o.value.id },
  { icon: 'ri:map-pin-2-line', srLabel: 'Lieu', label: o.value.lieu ? `${o.value.lieu}${o.value.sansLieuFixe ? ' · Poste itinérant' : ''}` : 'Lieu à préciser' },
  ...(o.value.categorie ? [{ icon: 'ri:price-tag-3-line', srLabel: 'Catégorie', label: `Catégorie ${o.value.categorie}` }] : []),
  ...(o.value.etat === 'publiee'
    ? [{ icon: 'ri:calendar-line', srLabel: 'Publication', label: `Jusqu'au ${dateLongue(o.value.dateFin)}` }]
    : o.value.etat === 'retiree'
      ? [{ icon: 'ri:calendar-line', srLabel: 'Publication', label: `${publicationTerminee(o.value) ? 'Terminée' : 'En pause'} ${le(dateHorsLigne(o.value))}` }]
      : []),
  ...(o.value.origineContenu === 'televersement' ? [{ icon: 'ri:upload-2-line', srLabel: 'Origine', label: 'Offre téléversée' }] : []),
])

// --- Champs obligatoires qui restent à remplir : avancement par étape à gauche, pour une offre en préparation ---
function choisirEtape(partie: PartieOffre) {
  const manque = champs.value.some(c => c.partie === partie && !c.ok)
  void allerBloc(partie, modifiable.value && manque)
}

// --- Onglets (revue UI équipe, 27/11/2026) : les trois parties de la création, puis l'activité. Remplacent « Accéder à ». ---
type Onglet = GroupeOffre | 'autorisation' | 'recrutement' | 'activite'
const onglet = ref<Onglet>(props.section === 'recrutement'
  ? 'recrutement'
  : withAuthorization.value && o.value.etat === 'brouillon' && (['demander', 'autorisation'].includes(props.section ?? '') || ['en_attente', 'refusee'].includes(o.value.validationEtat) || Boolean(o.value.correction && aDemander.value))
    ? 'autorisation'
    : 'annonce')
const avecEtapes = computed(() => onglet.value === 'annonce')
const avecColonne = computed(() => avecEtapes.value || (withAuthorization.value && o.value.etat === 'brouillon' && approvalPlacement.value === 'sidebar' && onglet.value !== 'autorisation'))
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
const LIBELLES_ONGLET: Record<GroupeOffre, string> = { demande: 'Demande d\'autorisation', annonce: 'Annonce', interne: 'Informations internes', candidature: 'Formulaire de candidature', diffusion: 'Diffusion' }
const onglets = computed<CspTabItem<Onglet>[]>(() => [
  // Offre en lecture seule (diffusion, #2931) : seulement l'annonce. Une offre téléversée par un organisme qui utilise
  // l'ATS (ingestion) a toutes ses parties, comme les autres.
  ...GROUPES.filter(g => !offreVerrouillee.value || g.id === 'annonce').flatMap(g => [
    { value: g.id, label: LIBELLES_ONGLET[g.id], icon: g.icone },
    ...(withAuthorization.value && g.id === 'annonce' && o.value.etat === 'brouillon'
      ? [{
          value: 'autorisation' as const,
          label: 'Autorisation de recrutement',
          icon: 'ri:shield-check-line',
          indicator: o.value.validationEtat === 'en_attente' || Boolean(o.value.correction) ? rappelAutorisation.value : undefined,
        }]
      : []),
  ]),
  // Onglet « Recrutement » pour une offre qui en a un (retour PO, 01/12/2026, piste à tester).
  ...(avecRecrutement.value ? [{ value: 'recrutement' as const, label: `Recrutement (${candidatures(o.value).total})`, icon: 'ri:team-line' }] : []),
  { value: 'activite', label: 'Historique d\'activité', icon: 'ri:history-line' },
])
const groupeActif = computed(() => GROUPES.find(g => g.id === onglet.value))
const etapesGroupeActif = computed(() => {
  const activeGroup = groupeActif.value
  return activeGroup ? etapesDe(o.value).filter(x => x.groupe === activeGroup.id) : []
})
// Historique d'activité, le plus récent d'abord.

// --- Blocs : un seul en modification à la fois ---
const edition = ref<PartieOffre | null>(null)
const verrouCandidature = computed(() => (o.value.etat === 'brouillon' ? undefined : o.value.modeCandidature === 'ats' ? 'Verrouillé : des candidats ont déjà postulé' : 'Verrouillé : offre déjà publiée'))
const coordonneesModifiables = computed(() => o.value.modeCandidature !== 'ats' && modifiable.value)
function verrouBloc(partie: PartieOffre) {
  if (o.value.etat === 'brouillon' && bloquee.value) {
    return 'Verrouillé : recrutement refusé'
  }
  return groupeDe(partie).id !== 'candidature' || (partie === 'mode' && coordonneesModifiables.value) ? undefined : verrouCandidature.value
}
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
    // Sites avec un délai (France Travail : 24 h) : la publication est demandée, pas encore en ligne (Alice, 30/11/2026).
    const differes = SITES_PARTENAIRES.filter(x => x.delaiHeures && nouveaux.includes(x.nom))
    const immediats = nouveaux.filter(n => !differes.some(d => d.nom === n))
    notifier([
      ...(immediats.length ? [`Offre publiée sur ${immediats.join(', ')}.`] : []),
      ...differes.map(d => `Publication demandée sur ${d.nom} : l'offre y sera en ligne sous ${d.delaiHeures} heures.`),
    ].join(' '))
    return
  }
  notifier(o.value.etat === 'publiee'
    ? `« ${titre} » enregistré : la modification est en ligne.`
    : withAuthorization.value && aDemander.value && demandeComplete.value
      ? `« ${titre} » enregistré. Vous pouvez ${o.value.correction ? 'renvoyer la demande' : 'demander l\'autorisation'}.`
      : `« ${titre} » enregistré.`)
}
// Depuis la liste, « Compléter » peut viser une étape.
if (props.section && etapesDe(o.value).some(e => e.id === props.section)) {
  void allerBloc(props.section as PartieOffre, true)
}

function envoyerDemande() {
  envoyer()
  onglet.value = 'autorisation'
  document.querySelectorAll('.ats__main, .csp-page-container').forEach(e => e.scrollTo({ top: 0 }))
}
// « Compléter l'annonce » ouvre le premier bloc à remplir sur place, sans repasser par le formulaire (Alice, 30/12/2026).
function completer() {
  const manque = champs.value.find(c => !c.ok)
  if (manque) {
    void allerBloc(manque.partie, true)
  }
}
async function remplir(partie: PartieOffre, label: string) {
  await allerBloc(partie, true)
  await allerAuChamp('.bloc--edition', label)
}

const apercu = ref(false)
const retrait = ref(false)
const suppression = ref(false)
const menu = computed(() => [
  {
    items: [
      ...(avecRecrutement.value ? [{ label: 'Voir le recrutement', icon: 'ri:team-line', onSelect: () => aller({ nom: 'recrutement', id: o.value.id }) }] : []),
      ...(offreVerrouillee.value || (withAuthorization.value && !peutCreer()) ? [] : [{ label: 'Dupliquer l’offre', icon: 'ri:file-copy-2-line', onSelect: () => dupliquer(o.value, { aller, notifier }) }]),
    ],
  },
  ...(o.value.etat === 'publiee' && peutPublier.value && !offreVerrouillee.value
    ? [{ items: [{ label: 'Mettre en pause', icon: 'ri:stop-circle-line', onSelect: () => (retrait.value = true) }] }]
    : []),
  // Brouillon créé par erreur (ticket #3017).
  ...(peutSupprimer(o.value) ? [{ items: [{ label: 'Supprimer le brouillon', icon: 'ri:delete-bin-line', destructive: true, onSelect: () => (suppression.value = true) }] }] : []),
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
    :titre="titreAffiche(o.titre) || 'Offre sans titre'"
    :fil="[{ label: 'Mes offres d\'emploi', to: '/offres' }, { label: o.titre || o.id }]"
    :retour="{ to: '/offres', label: 'Retour à mes offres d\'emploi' }"
    :bandeaux="bandeaux"
    :onglets="onglets"
  >
    <template #meta>
      <div class="meta">
        <span class="meta__statut">
          <CspBadge
            :label="etat.label"
            :type="etat.type"
            size="sm"
          />
        </span>
        <CspMetaList :items="meta" />
      </div>
    </template>
    <template #actions>
      <CspButton
        label="Aperçu"
        variant="tertiary-no-outline"
        size="sm"
        title="Aperçu candidat"
        @click="apercu = true"
      />
      <CspDropdownMenu
        v-if="menu.some(m => m.items.length)"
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
      <CspButton
        v-if="withAuthorization && aDemander && peutCreer() && onglet !== 'autorisation' && !edition"
        :label="o.correction ? 'Renvoyer la demande' : 'Demander l\'autorisation'"
        size="sm"
        icon="ri:send-plane-line"
        is-icon-left
        @click="onglet = 'autorisation'"
      />
      <CspButton
        v-else-if="withAuthorization && o.etat === 'brouillon' && aValiderParMoi(o) && onglet !== 'autorisation'"
        label="Répondre à la demande"
        size="sm"
        icon="ri:shield-check-line"
        is-icon-left
        @click="onglet = 'autorisation'"
      />
      <CspButton
        v-else-if="withAuthorization && o.etat === 'brouillon' && ['en_attente', 'validee'].includes(o.validationEtat) && restantsAnnonce && peutCreer()"
        label="Compléter l'annonce"
        size="sm"
        icon="ri:arrow-right-line"
        @click="completer"
      />
      <template v-if="peutPublier">
        <CspButton
          v-if="o.etat === 'brouillon' && (!withAuthorization || (o.validationEtat === 'validee' && !restantsAnnonce))"
          :label="withAuthorization ? 'Publier' : 'Vérifier et publier'"
          size="sm"
          icon="ri:arrow-right-line"
          @click="aller(ecranApercu(o))"
        />
        <CspButton
          v-else-if="enLigne && !offreVerrouillee"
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
      v-if="offreVerrouillee"
      #avant-onglets
    >
      <div class="fond fond--haut">
        <CspCallout
          variant="info"
          title-as="h2"
          title="Offre en lecture seule"
          description="Cette offre vient de l'outil de recrutement de votre organisme : vous ne pouvez ni la modifier, ni la prolonger, ni la mettre en pause ici. Pour gérer vos offres et vos candidatures depuis Choisir le Service Public, utilisez l'ATS."
        >
          <CspButton
            label="Contacter l'équipe CSPLab"
            variant="tertiary-no-outline"
            size="sm"
            icon="ri:arrow-right-line"
            @click="contacterEquipe"
          />
        </CspCallout>
      </div>
    </template>
    <template
      v-else-if="o.etat === 'publiee' && restants <= 7"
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
    <div :class="{ preparation: avecColonne }">
      <div
        v-if="avecColonne"
        class="colonne"
      >
        <NavEtapes
          v-if="avecEtapes"
          :offre="o"
          :active="edition ?? visible"
          groupe="annonce"
          seule="annonce"
          @choisir="choisirEtape"
        />
        <SuiviAutorisation
          v-if="withAuthorization && o.etat === 'brouillon' && approvalPlacement === 'sidebar' && onglet !== 'autorisation'"
          :offre="o"
          @demander="onglet = 'autorisation'"
        />
      </div>
      <div class="fond">
        <section
          v-if="groupeActif"
          :key="groupeActif.id"
          class="partie"
        >
          <header class="partie__tete">
            <h2 class="sr-only">
              {{ groupeActif.titre }}
            </h2>
            <p class="partie__aide">
              {{ groupeActif.aide }}
            </p>
          </header>
          <CspCallout
            v-if="withAuthorization && o.etat === 'brouillon' && o.validationEtat === 'validee' && restantsAnnonce && groupeActif.id === 'annonce'"
            variant="success"
            title-as="h3"
            :title="`Recrutement autorisé ${leComplet(o.validationObtenueLe)}`"
            :description="`Avant de publier, il reste à remplir : ${champs.filter(c => !c.ok).map(c => c.label).join(', ').toLowerCase()}.`"
          />
          <BlocEtape
            v-for="e in etapesGroupeActif"
            :key="e.id"
            :offre="o"
            :partie="e.id"
            :modifiable="modifiableBloc(e.id)"
            :verrouille="verrouBloc(e.id)"
            :edition="edition === e.id"
            :framed="sectionFraming === 'cards'"
            @update:edition="(v: boolean) => (edition = v ? e.id : null)"
            @enregistre="enregistreBloc"
            @renvoyer="envoyerDemande"
          />
        </section>

        <OngletAutorisation
          v-else-if="withAuthorization && onglet === 'autorisation'"
          :offre="o"
          @aller="remplir"
          @references="allerReferences"
          @completer="completer"
        />
        <OngletRecrutement
          v-else-if="onglet === 'recrutement'"
          :offre="o"
        />
        <!-- Historique d'activité, d'après la maquette Figma « Historique d'activité » (Alice, 30/11/2026) -->
        <HistoriqueOffre
          v-else
          :offre="o"
        />
      </div>
    </div>

    <GardeSocle
      v-if="withAuthorization"
      :offre="o"
    />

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

    <SupprimerBrouillon
      v-model:open="suppression"
      :offre="o"
    />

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
@use '../../shared/zones' as z;

.meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2) var(--csp-space-4);
}

.meta__statut {
  display: inline-flex;
  align-items: center;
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
  border: 1px solid var(--border-plain-warning);
  background: var(--background-contrast-warning);
  font-size: var(--csp-font-size-sm);
}

.preparation {
  @include z.zones;

  .fond {
    margin: 0;
  }
}

.colonne {
  position: sticky;
  top: var(--csp-space-4);
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);

  :deep(.etapes) {
    position: static;
  }

  @media (width <= 64rem) {
    position: static;
  }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}

.partie {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-8);
  scroll-margin-top: 4rem;
}

.partie__aide {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
}

.fond--haut {
  gap: var(--csp-space-4);
  max-width: none;
}
</style>
