<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import type { RubriqueEspace } from '../../shared/suivi/ColonneEspace.vue'
import type { EntreeMenuBas } from '../../shared/suivi/MenuBasMobile.vue'
import type { ModeCandidature } from '../offre/PageOffre.vue'
import type { OngletCandidature } from './DetailCandidatureOnglets.vue'
import { computed, nextTick, ref } from 'vue'
import CspToaster from '@/components/base/CspToast/CspToaster.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { offrePrincipale } from '../../data/candidatMock'
import { ajouterCandidatureEnvoyee, CANDIDAT, opportunites, reinitialiserSuivi } from '../../data/suiviMock'
import ColonneEspace from '../../shared/suivi/ColonneEspace.vue'
import EnTeteCandidat from '../../shared/suivi/EnTeteCandidat.vue'
import MenuBasMobile from '../../shared/suivi/MenuBasMobile.vue'
import PageConnexionMobile from '../mobile/PageConnexionMobile.vue'
import PageOffre from '../offre/PageOffre.vue'
import CandidatureOffre from './CandidatureOffre.vue'
import DetailCandidatureOnglets from './DetailCandidatureOnglets.vue'
import PageAccueilPublic from './PageAccueilPublic.vue'
import PageConversation from './PageConversation.vue'
import PageMonEspace from './PageMonEspace.vue'
import PageNosOffres from './PageNosOffres.vue'
import PageOutilsCarriere from './PageOutilsCarriere.vue'
import PageProfil from './PageProfil.vue'
import PageRecherchesSauvegardees from './PageRecherchesSauvegardees.vue'
import PanneauCandidature from './PanneauCandidature.vue'
import SuiviCandidatures from './SuiviCandidatures.vue'

// Parcours du suivi : liste → candidature → conversations. Sur ordinateur, les conversations
// s'ouvrent dans un panneau par-dessus la candidature ; sur téléphone, en pleine page.
const props = withDefaults(defineProps<{
  candidature?: string
  // Identifiant d'une conversation, ou 'nouvelle' pour écrire un nouveau message.
  conversation?: string
  onglet?: OngletCandidature
  // Parcours global (demande d'Alice, 19/12/2026) : `connecte: false` démarre déconnecté sur une
  // offre ; « Mon espace candidat » mène à la connexion, puis au suivi.
  connecte?: boolean
  // Mode de candidature de l'offre : sur la plateforme, sur un site tiers ou par mail (Alice, 21/12/2026).
  modeCandidature?: ModeCandidature
  // Déconnecté, page de départ : l'accueil du site ou directement l'offre.
  depart?: 'accueil' | 'offre'
}>(), { connecte: true, modeCandidature: 'plateforme', depart: 'accueil' })

reinitialiserSuivi()

const ordinateur = useMediaQuery('(width >= 48em)')

const candidatureId = ref(props.candidature ?? '')
const conversationId = ref(props.conversation ?? '')
// Onglet ouvert, gardé au retour d'une conversation sur téléphone.
const ongletCourant = ref<OngletCandidature>(props.onglet ?? 'offre')

type Session = 'deconnecte' | 'connexion' | 'connecte'
const session = ref<Session>(props.connecte ? 'connecte' : 'deconnecte')

// Page Profil, ouverte depuis « Voir mon profil ».
const profil = ref(false)
// « Mon espace », onglet du menu du bas sur téléphone (Alice, 30/12/2026).
const monEspace = ref(false)
// Rubrique de l'espace connecté (Alice, 30/12/2026) : sur ordinateur, choisie dans la colonne de
// gauche de l'accueil ; sur téléphone, « Recherches sauvegardées » est un onglet du menu du bas.
const rubrique = ref<RubriqueEspace>('suivi')
// Accueil connecté en deux colonnes sur ordinateur, sauf sur la page Profil.
const colonnes = computed(() => ordinateur.value && !profil.value)
// Pages du site : l'accueil de Choisir le service public (déconnecté), l'offre et sa candidature
// (Alice, 19/12/2026). `null` : l'espace candidat, connecté. « Postuler » connecte par
// FranceConnect au début de la candidature ; à la fermeture de la confirmation, retour à l'offre.
// « offres » : le moteur de recherche « Nos offres » (Alice, 30/12/2026), ouvert par l'onglet
// Offres, le menu Offres, la recherche de l'accueil et le fil d'Ariane de l'offre.
type PagePublique = 'accueil' | 'offres' | 'offre' | 'candidature'
const pagePublique = ref<PagePublique | null>(session.value === 'connecte' ? null : props.depart)

async function allerPublique(page: PagePublique) {
  profil.value = false
  monEspace.value = false
  rubrique.value = 'suivi'
  pagePublique.value = page
  await nextTick()
  window.scrollTo({ top: 0 })
}

async function changerSession(etat: Session) {
  session.value = etat
  profil.value = false
  monEspace.value = false
  rubrique.value = 'suivi'
  pagePublique.value = etat === 'deconnecte' ? 'accueil' : null
  candidatureId.value = ''
  conversationId.value = ''
  await nextTick()
  window.scrollTo({ top: 0 })
}
const opportunite = computed(() => opportunites.find(o => o.id === candidatureId.value) as
  (Opportunite & { statut: Exclude<Opportunite['statut'], 'sauvegardee'> }) | undefined)

// Version en onglets sur ordinateur : la candidature s'ouvre dans un panneau sur la liste.
const enPanneau = computed(() => ordinateur.value)
const panneauCandidature = computed({
  get: () => enPanneau.value && Boolean(opportunite.value),
  set: (ouvert) => {
    if (!ouvert) {
      candidatureId.value = ''
      conversationId.value = ''
    }
  },
})
// Candidature en modale sur l'offre (retenu par Alice, 21/12/2026) ; en pleine page sur téléphone.
const candidatureEnPage = computed(() => !ordinateur.value)
const pageConversation = computed(() => !ordinateur.value && Boolean(opportunite.value && conversationId.value))

// L'offre du proto complet est déjà dans le suivi comme candidature (envoyée depuis « Postuler »).
const dejaPostule = computed(() =>
  opportunites.some(o => o.id === offrePrincipale.id && o.statut !== 'sauvegardee'))

// Téléphone, connecté (Alice, 30/12/2026) : menu du bas, sous un en-tête compact. Il reste
// affiché sur la recherche, mais pas sur l'offre (son bouton Postuler est en bas), la candidature
// ni une conversation (sa zone de réponse est en bas).
const menuBas = computed(() => session.value === 'connecte' && !ordinateur.value && !pageConversation.value
  && (pagePublique.value === null || pagePublique.value === 'accueil' || pagePublique.value === 'offres'))
const entreeActive = computed<EntreeMenuBas>(() => {
  if (pagePublique.value === 'accueil' || pagePublique.value === 'offres') {
    return 'recherche'
  }
  if (profil.value || monEspace.value || rubrique.value === 'outils') {
    return 'espace'
  }
  return rubrique.value === 'recherches' ? 'alertes' : 'suivi'
})

async function allerMenu(entree: EntreeMenuBas) {
  if (entree === 'recherche') {
    await allerPublique('offres')
  }
  else if (entree === 'espace') {
    await allerEspace()
    monEspace.value = true
  }
  else if (entree === 'alertes') {
    await allerRubrique('recherches')
  }
  else {
    await allerEspace()
  }
}

async function allerRubrique(cible: RubriqueEspace) {
  await allerEspace()
  rubrique.value = cible
}

async function allerEspace(candidature = '') {
  pagePublique.value = null
  await aller(candidature)
}

async function ouvrirProfil() {
  await allerEspace()
  profil.value = true
  await nextTick()
  window.scrollTo({ top: 0 })
}

async function aller(candidature: string, conversation = '', onglet?: OngletCandidature) {
  profil.value = false
  monEspace.value = false
  rubrique.value = 'suivi'
  if (onglet) {
    ongletCourant.value = onglet
  }
  else if (candidature !== candidatureId.value) {
    ongletCourant.value = 'offre'
  }
  candidatureId.value = candidature
  conversationId.value = conversation
  if (enPanneau.value) {
    return
  }
  await nextTick()
  window.scrollTo({ top: 0 })
}
</script>

<template>
  <!-- Notifications du prototype (connexion FranceConnect dans « Postuler »). -->
  <CspToaster>
    <div class="espace">
      <EnTeteCandidat
        :connecte="session === 'connecte'"
        :nom="CANDIDAT"
        :actif="pagePublique === 'offres' || pagePublique === 'offre' || pagePublique === 'candidature' ? 'offres' : 'accueil'"
        @offres="allerPublique('offres')"
        @accueil="session === 'connecte' ? allerEspace() : changerSession('deconnecte')"
        @espace="changerSession('connexion')"
        @suivi="allerEspace()"
        @recherches="allerRubrique('recherches')"
        @deconnexion="changerSession('deconnecte')"
      />

      <main
        v-if="session === 'connexion' || pagePublique"
        class="espace__public"
        :class="{ 'espace__public--menu': menuBas }"
      >
        <PageConnexionMobile
          v-if="session === 'connexion'"
          sans-marque
          fc-obligatoire
          @connecter="changerSession('connecte')"
        />
        <PageAccueilPublic
          v-else-if="pagePublique === 'accueil'"
          @rechercher="allerPublique('offres')"
        />
        <div
          v-else-if="pagePublique === 'offres'"
          class="espace__offres"
        >
          <PageNosOffres @ouvrir="allerPublique('offre')" />
        </div>
        <template v-else>
          <PageOffre
            v-if="pagePublique === 'offre' || !candidatureEnPage"
            sans-en-tete
            :mode-candidature="modeCandidature"
            :deja-postule="dejaPostule"
            @offres="allerPublique('offres')"
            @postuler="allerPublique('candidature')"
          />
          <CandidatureOffre
            v-if="pagePublique === 'candidature'"
            :connecte="session === 'connecte'"
            @connecter="session = 'connecte'"
            @envoyee="ajouterCandidatureEnvoyee"
            @fermer="allerPublique('offre')"
            @voir="allerEspace(offrePrincipale.id)"
          />
        </template>
      </main>

      <main
        v-else
        class="espace__contenu"
      >
        <div
          class="espace__accueil"
          :class="{ 'espace__accueil--colonnes': colonnes }"
        >
          <ColonneEspace
            v-if="colonnes"
            v-model="rubrique"
            :nom="CANDIDAT"
            @profil="ouvrirProfil"
          />
          <div class="espace__rubrique">
            <PageProfil v-if="profil" />
            <PageMonEspace
              v-else-if="monEspace"
              :nom="CANDIDAT"
              @profil="ouvrirProfil"
              @deconnexion="changerSession('deconnecte')"
            />
            <PageConversation
              v-else-if="opportunite && pageConversation"
              :key="conversationId"
              :opportunite="opportunite"
              :conversation-id="conversationId"
              @retour="aller(candidatureId)"
              @ouverte="id => conversationId = id"
            />
            <DetailCandidatureOnglets
              v-else-if="opportunite && !enPanneau"
              :key="opportunite.id"
              v-model:onglet="ongletCourant"
              :opportunite="opportunite"
              :conversation="conversation"
              @retour="aller('')"
              @ouvrir-conversation="id => conversationId = id"
              @nouvelle-conversation="conversationId = 'nouvelle'"
            />
            <PageRecherchesSauvegardees v-else-if="rubrique === 'recherches'" />
            <PageOutilsCarriere v-else-if="rubrique === 'outils'" />
            <SuiviCandidatures
              v-else
              @ouvrir="(id, onglet) => aller(id, '', onglet)"
            />
          </div>
        </div>
      </main>

      <MenuBasMobile
        v-if="menuBas"
        :actif="entreeActive"
        @aller="allerMenu"
      />

      <PanneauCandidature
        v-if="opportunite && enPanneau"
        v-model:open="panneauCandidature"
        v-model:onglet="ongletCourant"
        :opportunite="opportunite"
        :conversation="conversation"
      />
    </div>
  </CspToaster>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.espace {
  min-height: 100vh;
  background-color: var(--background-default-grey);
}

.espace__offres {
  max-width: 79rem;
  margin: 0 auto;
  padding: var(--csp-space-4) var(--csp-space-4) var(--csp-space-12);
}

.espace__public--menu {
  padding-bottom: 7rem;
}

.espace__contenu {
  // Le bas laisse la dernière carte défiler au-dessus du menu flottant.
  padding: var(--csp-space-4) var(--csp-space-4) 7rem;
}

@include bp.from(bp.$md) {
  .espace__accueil--colonnes {
    display: grid;
    grid-template-columns: 17rem minmax(0, 1fr);
    gap: var(--csp-space-8);
    align-items: start;
  }

  .espace__accueil--colonnes .colonne {
    position: sticky;
    top: var(--csp-space-6);
    margin-top: var(--csp-space-4);
  }

  .espace__offres {
    padding: var(--csp-space-6) var(--csp-space-8) var(--csp-space-12);
  }

  .espace__contenu {
    max-width: 79rem;
    margin: 0 auto;
    padding: var(--csp-space-6) var(--csp-space-8) var(--csp-space-12);
  }
}
</style>
