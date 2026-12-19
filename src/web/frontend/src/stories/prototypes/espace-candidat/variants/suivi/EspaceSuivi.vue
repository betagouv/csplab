<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import type { OngletCandidature } from './DetailCandidatureOnglets.vue'
import { computed, nextTick, ref } from 'vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { ajouterCandidatureEnvoyee, CANDIDAT, opportunites, reinitialiserSuivi } from '../../data/suiviMock'
import EnTeteCandidat from '../../shared/suivi/EnTeteCandidat.vue'
import MenuBasMobile from '../../shared/suivi/MenuBasMobile.vue'
import CandidatureUnique from '../candidature-unique/CandidatureUnique.vue'
import PageConnexionMobile from '../mobile/PageConnexionMobile.vue'
import PageOffre from '../offre/PageOffre.vue'
import DetailCandidature from './DetailCandidature.vue'
import DetailCandidatureOnglets from './DetailCandidatureOnglets.vue'
import PageAccueilPublic from './PageAccueilPublic.vue'
import PageConversation from './PageConversation.vue'
import PageProfil from './PageProfil.vue'
import PanneauCandidature from './PanneauCandidature.vue'
import PanneauConversations from './PanneauConversations.vue'
import SuiviCandidatures from './SuiviCandidatures.vue'

// Parcours du suivi : liste → candidature → conversations. Sur ordinateur, les conversations
// s'ouvrent dans un panneau par-dessus la candidature ; sur téléphone, en pleine page.
const props = withDefaults(defineProps<{
  candidature?: string
  // Identifiant d'une conversation, ou 'nouvelle' pour écrire un nouveau message.
  conversation?: string
  // 'sections' : page d'après les maquettes ; 'onglets' : projection en onglets comme l'ATS.
  miseEnPage?: 'sections' | 'onglets'
  onglet?: OngletCandidature
  // Parcours global (demande d'Alice, 19/12/2026) : `connecte: false` démarre déconnecté sur une
  // offre ; « Mon espace candidat » mène à la connexion, puis au suivi.
  connecte?: boolean
}>(), { connecte: true })

reinitialiserSuivi()

const ordinateur = useMediaQuery('(width >= 48em)')

const candidatureId = ref(props.candidature ?? '')
const conversationId = ref(props.conversation ?? '')
// Onglet ouvert, gardé au retour d'une conversation sur téléphone.
const ongletCourant = ref<OngletCandidature>(props.onglet ?? 'offre')

type Session = 'deconnecte' | 'connexion' | 'connecte'
const session = ref<Session>(props.connecte ? 'connecte' : 'deconnecte')

// Page Profil, ouverte depuis le menu du compte.
const profil = ref(false)
// Déconnecté : l'accueil de Choisir le service public, puis la page offre (Alice, 19/12/2026).
// « Postuler » ouvre la candidature en une seule modalité (CandidatureUnique), puis revient à l'offre.
type PagePublique = 'accueil' | 'offre' | 'candidature'
const pagePublique = ref<PagePublique>('accueil')

async function allerPublique(page: PagePublique) {
  pagePublique.value = page
  await nextTick()
  window.scrollTo({ top: 0 })
}

async function changerSession(etat: Session) {
  session.value = etat
  profil.value = false
  pagePublique.value = 'accueil'
  candidatureId.value = ''
  conversationId.value = ''
  await nextTick()
  window.scrollTo({ top: 0 })
}
const opportunite = computed(() => opportunites.find(o => o.id === candidatureId.value) as
  (Opportunite & { statut: Exclude<Opportunite['statut'], 'sauvegardee'> }) | undefined)

const panneauOuvert = computed({
  get: () => props.miseEnPage !== 'onglets' && ordinateur.value && Boolean(opportunite.value && conversationId.value),
  set: (ouvert) => {
    if (!ouvert) {
      conversationId.value = ''
    }
  },
})
// Version en onglets sur ordinateur : la candidature s'ouvre dans un panneau sur la liste.
const enPanneau = computed(() => props.miseEnPage === 'onglets' && ordinateur.value)
const panneauCandidature = computed({
  get: () => enPanneau.value && Boolean(opportunite.value),
  set: (ouvert) => {
    if (!ouvert) {
      candidatureId.value = ''
      conversationId.value = ''
    }
  },
})
const pageConversation = computed(() => !ordinateur.value && Boolean(opportunite.value && conversationId.value))

async function ouvrirProfil() {
  await aller('')
  profil.value = true
  await nextTick()
  window.scrollTo({ top: 0 })
}

async function aller(candidature: string, conversation = '') {
  profil.value = false
  if (candidature !== candidatureId.value) {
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
  <div class="espace">
    <EnTeteCandidat
      :connecte="session === 'connecte'"
      :nom="CANDIDAT"
      :actif="session === 'deconnecte' && pagePublique !== 'accueil' ? 'offres' : 'accueil'"
      @offres="session === 'deconnecte' && allerPublique('offre')"
      @accueil="session === 'connecte' ? aller('') : changerSession('deconnecte')"
      @espace="changerSession('connexion')"
      @profil="ouvrirProfil"
      @deconnexion="changerSession('deconnecte')"
    />

    <main
      v-if="session !== 'connecte'"
      class="espace__public"
    >
      <PageAccueilPublic
        v-if="session === 'deconnecte' && pagePublique === 'accueil'"
        @rechercher="allerPublique('offre')"
      />
      <PageOffre
        v-else-if="session === 'deconnecte' && pagePublique === 'offre'"
        sans-en-tete
        @offres="allerPublique('accueil')"
        @postuler="allerPublique('candidature')"
      />
      <CandidatureUnique
        v-else-if="session === 'deconnecte'"
        sans-en-tete
        @envoyee="ajouterCandidatureEnvoyee"
        @fermer="allerPublique('offre')"
      />
      <PageConnexionMobile
        v-else
        sans-marque
        @connecter="changerSession('connecte')"
      />
    </main>

    <main
      v-else
      class="espace__contenu"
    >
      <PageProfil
        v-if="profil"
        @retour="aller('')"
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
        v-else-if="opportunite && miseEnPage === 'onglets' && !enPanneau"
        :key="opportunite.id"
        v-model:onglet="ongletCourant"
        :opportunite="opportunite"
        :conversation="conversation"
        @retour="aller('')"
        @ouvrir-conversation="id => conversationId = id"
        @nouvelle-conversation="conversationId = 'nouvelle'"
      />
      <DetailCandidature
        v-else-if="opportunite && miseEnPage !== 'onglets'"
        :opportunite="opportunite"
        @retour="aller('')"
        @ouvrir-conversation="id => conversationId = id"
        @nouvelle-conversation="conversationId = 'nouvelle'"
      />
      <SuiviCandidatures
        v-else
        @ouvrir="id => aller(id)"
      />
    </main>

    <MenuBasMobile v-if="session === 'connecte' && !pageConversation" />

    <PanneauCandidature
      v-if="opportunite && enPanneau"
      v-model:open="panneauCandidature"
      v-model:onglet="ongletCourant"
      :opportunite="opportunite"
      :conversation="conversation"
    />

    <PanneauConversations
      v-if="opportunite"
      v-model:open="panneauOuvert"
      v-model:selection="conversationId"
      :opportunite="opportunite"
    />
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.espace {
  min-height: 100vh;
  background-color: var(--background-default-grey);
}

.espace__contenu {
  // Le bas laisse la dernière carte défiler au-dessus du menu flottant.
  padding: var(--csp-space-4) var(--csp-space-4) 7rem;
}

@include bp.from(bp.$md) {
  .espace__contenu {
    max-width: 79rem;
    margin: 0 auto;
    padding: var(--csp-space-6) var(--csp-space-8) var(--csp-space-12);
  }
}
</style>
