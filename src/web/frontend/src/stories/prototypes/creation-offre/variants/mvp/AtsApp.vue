<script setup lang="ts">
import type { OrdreEtapes, PlacementSocle } from './etapes'
import type { ApprovalPlacement, AuthorizationMark, Ecran, SaveLabelsMode, SectionFraming, StepperVariant, ValidatorEntry, ValidatorWorkspace } from './nav'
import { computed, provide, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import VraiesPages from '../../vraie-app/VraiesPages.vue'
import AutorisationsListe from './AutorisationsListe.vue'
import { choisirOrdre, choisirPlacement } from './etapes'
import { AFFICHAGE_COMPETENCES, APPROVAL_PLACEMENT, AUTHORIZATION_MARK, NAV, NAV_ALLEGEE, SAVE_LABELS, SECTION_FRAMING, STEPPER_VARIANT, VALIDATOR_ENTRY, VALIDATOR_WORKSPACE, WITH_AUTHORIZATION } from './nav'
import OffreEspace from './OffreEspace.vue'
import OffresListe from './OffresListe.vue'
import { mettreEnLigne } from './publication'
import RedactionOffre from './RedactionOffre.vue'
import { compte, db, nouvelleOffre, retraitsAutomatiques, sitesDesactives, UTILISATEUR } from './store'
import { aiguiller } from './suivi'

// Racine du proto « Offres avec autorisation ». Le menu latéral change la route ; la racine la suit.
// `publier` : simule un agent sans le droit « Publier » (il prépare l'offre, un autre la met en ligne).
// `competences` : affichage des compétences à comparer ; `sansLinkedin` : LinkedIn désactivé par l'organisme (retour PO, 01/12/2026).
const props = withDefaults(defineProps<{ depart?: Ecran, publier?: boolean, competences?: 'colonnes' | 'tags', sansLinkedin?: boolean, ordre?: OrdreEtapes, navAllegee?: boolean, placement?: PlacementSocle, authorizationMark?: AuthorizationMark, approvalPlacement?: ApprovalPlacement, validatorEntry?: ValidatorEntry, validatorWorkspace?: ValidatorWorkspace, withAuthorization?: boolean, organismeAts?: boolean, sectionFraming?: SectionFraming, saveLabels?: SaveLabelsMode, stepperVariant?: StepperVariant, connecte?: string }>(), { depart: () => ({ nom: 'offres' }), publier: true, competences: 'colonnes', sansLinkedin: false, ordre: 'classique', navAllegee: true, placement: 'sur_place', authorizationMark: 'mention', approvalPlacement: 'sidebar', validatorEntry: 'tab', validatorWorkspace: 'linked', withAuthorization: true, organismeAts: true, sectionFraming: 'cards', saveLabels: 'explicit-save', stepperVariant: undefined, connecte: UTILISATEUR })
// `ordre` : ordre des étapes de l'annonce, classique ou « en entonnoir » (Alice, 10/12/2026).
choisirOrdre(props.ordre)
// `placement` : où le demandeur trouve le socle de la demande d'autorisation (Alice, 11/12/2026). Après l'ordre, qu'il remplace.
choisirPlacement(props.withAuthorization ? props.placement : 'sur_place')
watch(() => props.withAuthorization, (enabled) => {
  db.organisme.validationActive = enabled
  if (!enabled) {
    choisirPlacement('sur_place')
  }
}, { immediate: true })
// `organismeAts` : l'organisme gère ses offres dans l'ATS ; sinon ses offres téléversées sont en lecture seule (#2931).
watch(() => props.organismeAts, (ats) => {
  db.organisme.utiliseAts = ats
}, { immediate: true })
watch(() => props.placement, (placement) => {
  if (props.withAuthorization) {
    choisirPlacement(placement)
  }
})
provide(AFFICHAGE_COMPETENCES, props.competences)
// `navAllegee` : bloc de suivi des étapes allégé, à tester (Alice, 10/12/2026).
provide(NAV_ALLEGEE, props.navAllegee)
provide(STEPPER_VARIANT, computed(() => props.stepperVariant ?? (props.navAllegee ? 'compact-stacked' : 'detailed')))
provide(WITH_AUTHORIZATION, computed(() => props.withAuthorization))
provide(AUTHORIZATION_MARK, computed(() => (props.withAuthorization ? props.authorizationMark : 'none')))
provide(APPROVAL_PLACEMENT, computed(() => props.approvalPlacement))
provide(VALIDATOR_ENTRY, computed(() => props.validatorEntry))
provide(VALIDATOR_WORKSPACE, computed(() => props.validatorWorkspace))
provide(SECTION_FRAMING, computed(() => props.sectionFraming))
provide(SAVE_LABELS, computed(() => props.saveLabels))
sitesDesactives.ids = props.sansLinkedin ? ['linkedin'] : []

compte.nom = props.connecte
const moi = db.organisme.agents.find(a => a.nom === compte.nom)
if (moi && compte.nom === UTILISATEUR) {
  moi.publier = props.publier
}
retraitsAutomatiques()

const ecran = ref<Ecran>(props.depart.nom === 'creation' ? { nom: 'rediger', id: nouvelleOffre(undefined, 'manuel').id, demande: props.withAuthorization || undefined } : aiguiller(props.depart))
const flash = ref<string | null>(null)
let timer: ReturnType<typeof setTimeout> | undefined

const router = useRouter()
const route = useRoute()
const LISTES: Record<string, Ecran> = { '/accueil': { nom: 'offres' }, '/offres': { nom: 'offres' }, '/autorisations': { nom: 'autorisations' }, '/recrutements': { nom: 'recrutements' }, '/parametres': { nom: 'parametres' } }

function chemin(e: Ecran): string {
  if ('id' in e) {
    return `/${e.nom}/${e.id}`
  }
  return e.nom === 'creation' ? `/creation-${Date.now()}` : `/${e.nom}`
}
// Le routeur de Storybook est partagé entre les stories : on l'aligne sur l'écran de départ.
void router.replace(chemin(ecran.value))

function aller(e: Ecran) {
  // « Créer une offre » ouvre directement le formulaire vide (retour Alice du 25/11/2026) : plus d'écran de choix.
  if (e.nom === 'creation') {
    e = { nom: 'rediger', id: nouvelleOffre(undefined, 'manuel').id, demande: props.withAuthorization || undefined }
  }
  const aPublier = e.nom === 'publier' ? e.id : undefined
  const offre = aPublier && db.offres.find(o => o.id === aPublier)
  if (offre) {
    e = mettreEnLigne(offre)
  }
  // Une vue par état de l'offre (proposition d'Alice, 30/12/2026) : formulaire tant qu'elle n'est pas engagée.
  e = aiguiller(e)
  ecran.value = e
  void router.replace(chemin(e))
  document.querySelector('.csp-page-container')?.scrollTo({ top: 0 })
}

const DETAILS = /^\/(offre|rediger|recrutement)\/(.+)$/
watch(() => route.path, (p) => {
  const d = DETAILS.exec(p)
  const lu = LISTES[p] ?? (d ? { nom: d[1], id: d[2] } as Ecran : undefined)
  const e = lu && aiguiller(lu)
  if (e && chemin(e) !== chemin(ecran.value)) {
    ecran.value = e
  }
})

function notifier(texte: string) {
  flash.value = texte
  clearTimeout(timer)
  timer = setTimeout(() => (flash.value = null), 4000)
}

provide(NAV, { ecran, aller, notifier, flash })
</script>

<template>
  <OffresListe
    v-if="ecran.nom === 'offres'"
    :key="ecran.filtre ?? 'toutes'"
    :filtre="ecran.filtre"
  />
  <AutorisationsListe
    v-else-if="ecran.nom === 'autorisations'"
    :key="ecran.onglet ?? 'a_traiter'"
    :onglet-initial="ecran.onglet"
  />
  <RedactionOffre
    v-else-if="ecran.nom === 'rediger'"
    :id="ecran.id"
    :key="`r-${ecran.id}`"
    :etape="ecran.etape"
    :demande="ecran.demande"
  />
  <OffreEspace
    v-else-if="ecran.nom === 'offre'"
    :id="ecran.id"
    :key="`o-${ecran.id}-${ecran.section ?? ''}`"
    :section="ecran.section"
  />
  <!-- Vrais écrans de l'application (30/11/2026) ; l'ancienne reproduction reste dans RecrutementsListe.vue et RecrutementOffre.vue. -->
  <VraiesPages
    v-else-if="ecran.nom === 'recrutement'"
    :key="`rec-${ecran.id}-${ecran.vue ?? ''}`"
    :offre-id="ecran.id"
    :vue="ecran.vue"
  />
  <VraiesPages
    v-else-if="ecran.nom === 'recrutements'"
    key="recrutements"
  />
  <!-- Vrais Paramètres de l'organisme (Alice, 01/12/2026) ; l'ancien écran du proto (droits Créer et Publier) reste dans Parametres.vue. -->
  <VraiesPages
    v-else-if="ecran.nom === 'parametres'"
    key="parametres"
    zone="parametres"
  />
</template>
