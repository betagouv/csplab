<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Fiche, Offre } from './store'
import { computed, inject, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspCombobox from '@/components/base/CspCombobox/CspCombobox.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import FieldRow from '../../shared/FieldRow.vue'
import { aMettreEnForme, mettreEnForme, useManquants } from './aide'
import ChampDate from './ChampDate.vue'
import ChampOffre from './ChampOffre.vue'
import ChampSimple from './ChampSimple.vue'
import ChoixMultiple from './ChoixMultiple.vue'
import EditeurTexte from './EditeurTexte.vue'
import { ordreEtapes, placementSocle } from './etapes'
import LieuxPoste from './LieuxPoste.vue'
import { AFFICHAGE_COMPETENCES, useNav } from './nav'
import NiveauCompetence from './NiveauCompetence.vue'
import { avecDateVacance, CATEGORIES, COMPETENCES_RMFP, contenuDepuisFiche, CORPS, db, FAMILLES, LANGUES, LIMITES, metier, METIERS, MOTIFS_DEPART, MOTIFS_RECRUTEMENT, STATUTS_POSTE, teletravailOuiNon, TEMPS_TRAVAIL, titreAffiche, typeCompetence } from './store'
import TexteRiche from './TexteRiche.vue'

// Champs de l'annonce (ce que lit le candidat sur Choisir le Service Public, D311-8), découpés en étapes (retour PO, F1) :
// `partie` choisit l'étape affichée. Les champs obligatoires portent un astérisque (F5) et ne sont contrôlés qu'au moment
// de publier. Versant et organisme de rattachement ne sont plus demandés : ils viennent de l'organisme (F7).
const props = defineProps<{ offre: Offre, partie: PartieOffre, fiche?: Fiche, lectureSeule?: boolean }>()
const { notifier } = useNav()
const o = computed(() => props.offre)

const opts = (l: string[], vide: string) => [{ value: 'aucun', label: vide }, ...l.map(v => ({ value: v, label: v }))]
function modele(cle: 'categorie' | 'statutPoste' | 'metier' | 'fondementJuridique' | 'motifRecrutement' | 'motifDepart' | 'groupeRifseep') {
  return computed({
    get: () => o.value[cle] || 'aucun',
    set: (v: string) => (o.value[cle] = v === 'aucun' ? '' : v),
  })
}
const categorie = modele('categorie')
const statutPoste = modele('statutPoste')
// Variante 1 : motif de recrutement, agent remplacé et motif de départ dans le cadre du recrutement (Alice, 11/12/2026).
const surPlace = placementSocle.valeur === 'sur_place'
const avecAgent = computed(() => ['Remplacement', 'Renouvellement'].includes(o.value.motifRecrutement))
function modeleVide(cle: 'motifRecrutement' | 'motifDepart') {
  return computed({
    get: () => o.value[cle] || 'aucun',
    set: (v: string) => (o.value[cle] = v === 'aucun' ? '' : v),
  })
}
const motif = modeleVide('motifRecrutement')
const depart = modeleVide('motifDepart')
const fondement = modele('fondementJuridique')
const temps = computed({ get: () => o.value.tempsTravail || 'aucun', set: (v: string) => (o.value.tempsTravail = v === 'aucun' ? '' : v) })
const OPTIONS_QUOTITE = [
  ...TEMPS_TRAVAIL,
]
// Champs facultatifs à liste : « aucun » = non renseigné.
function choix(cle: 'natureContrat' | 'niveauExperience' | 'niveauEtudes' | 'management') {
  return computed({
    get: () => o.value[cle] || 'aucun',
    set: (v: string) => (o.value[cle] = v === 'aucun' ? '' : v),
  })
}
const natureContrat = choix('natureContrat')
const experience = choix('niveauExperience')
const etudes = choix('niveauEtudes')
const management = choix('management')
const CONTRATS = ['Contrat à durée déterminée (CDD)', 'Contrat à durée indéterminée (CDI)', 'Contrat de projet']
const EXPERIENCES = ['Débutant accepté', 'Confirmé (2 à 5 ans)', 'Expert (plus de 5 ans)']
// Doctorat ajouté (retours tests, 09/12/2026, cité par un seul groupe).
const ETUDES = ['Sans diplôme', 'CAP, BEP', 'Baccalauréat', 'Bac + 2', 'Bac + 3', 'Bac + 5', 'Doctorat (Bac + 8)']
const contractuels = computed(() => o.value.ouvertA.includes('contractuel'))
const fonctionnaires = computed(() => o.value.ouvertA.includes('titulaire'))
// Harmonisation (Alice, 10/12/2026) : boutons radio, l'un sous l'autre, pour un choix obligatoire de 3 options au plus ;
// liste déroulante sinon, et toujours pour un choix facultatif, qui garde « Non renseigné ».
const radio = (l: string[]) => l.map(v => ({ value: v, label: v }))
// Limites de caractères, lues par une fonction dans le gabarit.
function limite(champ: keyof typeof LIMITES): number {
  return LIMITES[champ]
}

// Champs du tableau de la PO (« Création manuelle des offres ») absents jusque-là.
const DIPLOMES_ETAT = ['Infirmier', 'Assistant de service social', 'Éducateur spécialisé', 'Masseur-kinésithérapeute', 'Sage-femme', 'Psychomotricien', 'Ergothérapeute', 'Manipulateur en électroradiologie médicale']
const SPECIALISATIONS = ['Administration générale', 'Droit public', 'Finances publiques', 'Ressources humaines', 'Numérique', 'Environnement', 'Urbanisme', 'Santé', 'Social']
const NIVEAUX_LANGUE = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'Langue maternelle']
const diplome = choixLibre('diplomeEtat')
const specialisation = choixLibre('specialisation')
function choixLibre(cle: 'diplomeEtat' | 'specialisation') {
  return computed({
    get: () => o.value[cle] || 'aucun',
    set: (v: string) => (o.value[cle] = v === 'aucun' ? '' : v),
  })
}
// Télétravail : Oui / Non (Alice, 10/12/2026) ; « Oui » s'affiche « Télétravail possible » côté candidat. Les anciennes
// valeurs (« Pas de télétravail », « 2 jours… ») sont lues comme Non ou Oui.
const teletravail = computed<string>({
  get: () => teletravailOuiNon(o.value.teletravail) || 'aucun',
  set: (v: string) => (o.value.teletravail = v === 'aucun' ? '' : v),
})
const manquants = useManquants()
const nomOrganisme = db.organisme.nom
const entonnoir = computed(() => ordreEtapes.valeur === 'entonnoir')
// Variante 2 (Alice, 11/12/2026) : les champs du socle s'affichent dans la première étape « Le recrutement à autoriser »
// au lieu de leur étape habituelle. `ici(p)` : l'étape où s'affiche un champ du socle rangé d'ordinaire dans `p`.
function ici(p: PartieOffre): PartieOffre {
  return placementSocle.valeur === 'en_tete' ? 'demande' : p
}
// Intitulé suggéré d'après le métier, s'il est déjà choisi (retour à l'étape du cadre ; Alice, 10/12/2026).
const suggestionTitre = computed(() => {
  const m = entonnoir.value ? metier(o.value.metier) : undefined
  return m && m.libelle !== o.value.titre.trim() ? m.libelle : ''
})
const presentationOrganisme = computed(() => db.organisme.presentation ?? '')
const superviseurOrganisme = computed(() => db.organisme.superviseur)
const pageEmployeur = computed(() => db.organisme.pageEmployeur ?? '')
// Langues : chacune avec son niveau (obligatoire si la langue est ajoutée).
const langues = computed(() => o.value.languesListe ?? [])
function synchroLangues() {
  o.value.langues = langues.value.filter(l => l.langue.trim()).map(l => (l.niveau ? `${l.langue} (${l.niveau})` : l.langue)).join(', ')
}
// Langue choisie dans une liste fixe (retour PO) ; une langue déjà ajoutée n'est plus proposée.
function optionsLangue(actuelle: string) {
  return opts(LANGUES.filter(x => x === actuelle || !langues.value.some(y => y.langue === x)), 'Choisir une langue')
}
function ajouterLangue() {
  o.value.languesListe = [...langues.value, { langue: '', niveau: '' }]
}
function retirerLangue(i: number) {
  o.value.languesListe = langues.value.filter((_, j) => j !== i)
  synchroLangues()
}

// Famille et métier du RMFP+ dans l'ordre qu'on veut (retour PO, 01/12/2026 ; famille affichée en premier, Alice) : un métier choisi en premier remplit sa
// famille ; une famille choisie en premier resserre la liste des métiers. Les deux se cherchent en tapant (beaucoup de
// métiers). Les compétences du métier s'affichent déjà cochées ; on peut en retirer, et en ajouter depuis le RMFP.
function sansAccent(t: string) {
  return t.normalize('NFD').replace(/[\u0300-\u036F]/g, '').toLowerCase().trim()
}
// La liste se resserre sur ce qu'on tape ; elle reste entière quand le champ affiche juste le choix fait.
function chercher<T extends { label: string }>(liste: T[], terme: string, choisi: string): T[] {
  const t = sansAccent(terme)
  return !t || terme === choisi ? liste : liste.filter(x => sansAccent(x.label).includes(t))
}
const rechercheFamille = ref('')
const rechercheMetier = ref('')
const famille = computed({
  get: () => o.value.famille || metier(o.value.metier)?.domaine || null,
  set: (v: string | null) => {
    o.value.famille = v ?? ''
    if (o.value.metier && metier(o.value.metier)?.domaine !== o.value.famille) {
      o.value.metier = ''
      o.value.competences = []
      rechercheMetier.value = ''
    }
  },
})
const OPTIONS_FAMILLE = computed(() => chercher(FAMILLES.map(f => ({ value: f, label: f })), rechercheFamille.value, famille.value ?? ''))
const metierChoisi = computed({
  get: () => o.value.metier || null,
  set: (v: string | null) => {
    o.value.metier = v ?? ''
    o.value.competences = [...(metier(o.value.metier)?.competences ?? [])]
    // Le métier remplit sa famille.
    // (le texte affiché dans le champ Famille est mis à jour à la main : il ne suit pas un changement venu d'ailleurs.)
    if (v) {
      o.value.famille = metier(v)?.domaine ?? ''
      rechercheFamille.value = o.value.famille
    }
  },
})
// Sans rien taper : les métiers de la famille choisie. En tapant : tous les métiers, pour ne pas bloquer sur la famille ;
// en choisir un d'une autre famille change la famille.
const OPTIONS_METIER = computed(() => {
  const choisi = metier(o.value.metier)?.libelle ?? ''
  const tape = Boolean(sansAccent(rechercheMetier.value)) && rechercheMetier.value !== choisi
  const liste = METIERS.filter(m => tape || !famille.value || m.domaine === famille.value)
  return chercher(liste.map(m => ({ value: m.id, label: m.libelle, description: m.domaine })), rechercheMetier.value, choisi)
})
const optionsCompetences = computed(() => [...new Set([...(metier(o.value.metier)?.competences ?? []), ...o.value.competences])].map(c => ({ value: c, label: c })))
function cocherCompetence(c: string, v: boolean) {
  o.value.competences = v ? [...o.value.competences, c] : o.value.competences.filter(x => x !== c)
  if (!v) {
    choisirNiveau(c, undefined)
  }
}
// Niveau attendu, de 1 à 3, facultatif (Alice, 10/12/2026).
function choisirNiveau(c: string, n?: number) {
  const niveaux = { ...o.value.niveauxCompetences }
  if (n) {
    niveaux[c] = n
  }
  else {
    delete niveaux[c]
  }
  o.value.niveauxCompetences = niveaux
}
// Ajout à la main (Alice, 01/12/2026) : bouton « Ajouter des compétences » qui ouvre un panneau latéral, avec une
// recherche et des cases à cocher. Les compétences déjà choisies y sont précochées (Alice) : on peut aussi les décocher ;
// « Valider » remplace la sélection de l'offre.
const panneauCompetences = ref(false)
const rechercheCompetence = ref('')
const selection = ref<string[]>([])
// Filtre par type : la liste mélangeait savoir-faire et connaissances (retours tests, 09/12/2026).
const typePanneau = ref<'tous' | 'Savoir-faire' | 'Connaissance'>('tous')
const TYPES_PANNEAU = [
  { value: 'tous' as const, label: 'Toutes' },
  { value: 'Savoir-faire' as const, label: 'Savoir-faire' },
  { value: 'Connaissance' as const, label: 'Connaissances' },
]
const competencesPanneau = computed(() => [...new Set([...COMPETENCES_RMFP, ...o.value.competences])]
  .sort((a, b) => a.localeCompare(b, 'fr'))
  .filter(c => typePanneau.value === 'tous' || typeCompetence(c) === typePanneau.value)
  .filter(c => sansAccent(c).includes(sansAccent(rechercheCompetence.value))))
function ouvrirPanneauCompetences() {
  rechercheCompetence.value = ''
  typePanneau.value = 'tous'
  selection.value = [...o.value.competences]
  panneauCompetences.value = true
}
function cocherSelection(c: string, v: boolean) {
  selection.value = v ? [...selection.value, c] : selection.value.filter(x => x !== c)
}
function validerCompetences() {
  const ajoutees = selection.value.filter(c => !o.value.competences.includes(c)).length
  const retirees = o.value.competences.filter(c => !selection.value.includes(c)).length
  o.value.competences = [...o.value.competences.filter(c => selection.value.includes(c)), ...selection.value.filter(c => !o.value.competences.includes(c))]
  if (ajoutees || retirees) {
    notifier(`${[
      ajoutees ? `${ajoutees} compétence${ajoutees > 1 ? 's ajoutées' : ' ajoutée'}` : '',
      retirees ? `${retirees} retirée${retirees > 1 ? 's' : ''}` : '',
    ].filter(Boolean).join(', ')}.`)
  }
  panneauCompetences.value = false
}
// Deux affichages à comparer (retour PO, 01/12/2026) : savoir-faire et connaissances en deux colonnes, ou une seule
// liste avec une étiquette de couleur par type. Choisi par la story.
const affichageCompetences = inject<'colonnes' | 'tags'>(AFFICHAGE_COMPETENCES, 'colonnes')
const colonnesCompetences = computed(() => (['Savoir-faire', 'Connaissance'] as const).map(type => ({
  type,
  titre: type === 'Savoir-faire' ? 'Savoir-faire' : 'Connaissances',
  liste: optionsCompetences.value.filter(c => typeCompetence(c.value) === type),
})))

// Corps et grades : plusieurs choix dans une liste fixe ; les grades proposés sont ceux des corps choisis (retour PO).
const optionsCorps = computed(() => CORPS.filter(c => !o.value.categorie || c.categorie === o.value.categorie).map(c => c.nom))
const corpsActuels = computed(() => o.value.corpsListe ?? (o.value.corps ? [o.value.corps] : []))
const optionsGrades = computed(() => [...new Set(CORPS.filter(c => corpsActuels.value.includes(c.nom)).flatMap(c => c.grades))])
const gradesChoisis = computed({
  get: () => o.value.gradesListe ?? (o.value.grade ? [o.value.grade] : []),
  set: (v: string[]) => {
    o.value.gradesListe = v
    o.value.grade = v.join(', ')
  },
})
const corpsChoisis = computed({
  get: () => corpsActuels.value,
  set: (v: string[]) => {
    o.value.corpsListe = v
    o.value.corps = v.join(', ')
    gradesChoisis.value = gradesChoisis.value.filter(g => optionsGrades.value.includes(g))
  },
})

// Nature de l'emploi (retour PO, F8) : un seul choix parmi trois, plutôt que deux cases à cocher.
const OUVERT = [
  { value: 'titulaire', label: 'Fonctionnaires uniquement' },
  { value: 'les_deux', label: 'Fonctionnaires et contractuels' },
  { value: 'contractuel', label: 'Contractuels uniquement' },
]
const ouvertA = computed({
  get: () => (o.value.ouvertA.length === 2 ? 'les_deux' : o.value.ouvertA[0] ?? ''),
  set: (v: string) => (o.value.ouvertA = v === 'les_deux' ? ['titulaire', 'contractuel'] : v ? [v] : []),
})
// Cadre légal du choix (retours tests, 09/12/2026). Textes provisoires, à faire valider par la DGAFP.
const AIDE_OUVERT: Record<string, string> = {
  titulaire: 'Les emplois permanents sont en principe occupés par des fonctionnaires. Ce choix ferme le poste aux contractuels : aucun contrat ne pourra être signé.',
  les_deux: 'Le poste reste ouvert aux fonctionnaires ; un contractuel peut être recruté dans les cas prévus par la loi (fondement juridique ci-dessous).',
  contractuel: 'Possible seulement dans les cas prévus par la loi, par exemple un besoin temporaire ou un contrat de projet. Le fondement juridique est demandé ci-dessous.',
}
// L'aide s'affiche sous la réponse choisie (retours tests, 09/12/2026).
const optionsOuvert = computed(() => OUVERT.map(x => ({ ...x, hint: x.value === ouvertA.value ? AIDE_OUVERT[x.value] : undefined })))
// Fondement juridique : chaque article expliqué, avec un lien Légifrance (retours tests, 09/12/2026). Explications et
// liens provisoires, à faire valider par un juriste (liens vers la recherche Légifrance, à remplacer par l'article).
const FONDEMENTS = ['Article L332-2 (besoins permanents)', 'Article L332-8 (emplois de catégorie A)', 'Article L332-23 (accroissement temporaire)', 'Article L332-24 (contrat de projet)']
const EXPLICATIONS_FONDEMENT: Record<string, string> = {
  'Article L332-2 (besoins permanents)': 'Emploi permanent, quand aucun fonctionnaire ne peut l\'occuper ou que la nature des fonctions le justifie.',
  'Article L332-8 (emplois de catégorie A)': 'Emploi de catégorie A, quand la nature des fonctions ou les besoins du service le justifient.',
  'Article L332-23 (accroissement temporaire)': 'Surcroît d\'activité temporaire ou saisonnier, pour une durée limitée.',
  'Article L332-24 (contrat de projet)': 'Projet ou opération identifiés : le contrat prend fin avec le projet.',
}
const legifrance = (f: string) => `https://www.legifrance.gouv.fr/search/code?tab_selection=code&query=${encodeURIComponent(f.split(' (')[0]!.replace('Article ', ''))}%20code%20g%C3%A9n%C3%A9ral%20de%20la%20fonction%20publique`
// Nombre de postes : liste déroulante de 1 à 10, 1 par défaut (Alice, 10/12/2026). Au-delà de 1, un texte explique
// l'usage (plusieurs postes identiques) ; revenir à 1 le retire.
if (!o.value.nbPostes) {
  o.value.nbPostes = '1'
}
const plusieursPostes = computed(() => Number(o.value.nbPostes) > 1)
const OPTIONS_POSTES = Array.from({ length: 10 }, (_, i) => ({ value: String(i + 1), label: String(i + 1) }))
// Lien vers l'avis au Journal officiel : vérifié (retours tests, 09/12/2026, cité par un seul groupe).
const erreurJO = computed(() => {
  const l = (o.value.lienJO ?? '').trim()
  return l && !/^https:\/\/(?:www\.)?legifrance\.gouv\.fr\//.test(l) ? 'Le lien doit mener à l\'avis publié sur Légifrance (https://www.legifrance.gouv.fr/…).' : undefined
})
// Date de vacance non connue, pour un poste susceptible d'être vacant (retours tests, 09/12/2026).
const susceptible = computed(() => o.value.statutPoste === 'Poste susceptible d\'être vacant')
const vacanceInconnue = computed({
  get: () => susceptible.value && Boolean(o.value.dateVacanceInconnue),
  set: (v: boolean) => {
    o.value.dateVacanceInconnue = v
    if (v) {
      o.value.dateVacance = ''
    }
  },
})

// « Repris de la fiche » tant que le texte est identique à ce que la fiche propose.
const source = computed(() => (props.fiche ? contenuDepuisFiche(props.fiche) : undefined))
type CleTexte = 'titre' | 'presentation' | 'missions' | 'profil' | 'lieu'
const avecFiche = computed(() => Boolean(props.fiche) && (o.value.origineContenu === 'fiche' || o.value.origineContenu === 'fichier'))
function repris(cle: CleTexte) {
  return avecFiche.value && Boolean(source.value?.[cle]) && o.value[cle] === source.value?.[cle]
}
function modifie(cle: CleTexte) {
  return avecFiche.value && Boolean(source.value?.[cle]) && !repris(cle)
}
function restaurer(cle: CleTexte) {
  o.value[cle] = source.value?.[cle] ?? o.value[cle]
}
function formater() {
  o.value.missions = mettreEnForme(o.value.missions)
  notifier('Mise en forme appliquée : une mission par ligne. Aucun mot n\'a été changé.')
}
</script>

<template>
  <div class="annonce">
    <!-- Étape « Le poste ». Entonnoir (Alice, 10/12/2026) : l'intitulé est la première question du cadre du
         recrutement (ce bloc ne garde alors que lui, placé en tête par `order`) ; « Le poste » garde le descriptif. -->
    <div
      v-if="partie === ici(entonnoir ? 'cadre' : 'poste')"
      class="groupe"
      :class="{ 'groupe--titre': entonnoir && partie === 'cadre' }"
    >
      <ChampOffre
        :offre="o"
        champ="titre"
        label="Intitulé de l'offre"
        obligatoire
        hint="Compréhensible hors de l'administration, sans sigle"
        for-id="a-titre"
        :repris="repris('titre')"
        :modifie="modifie('titre')"
        :compteur="{ texte: o.titre, max: limite('titre') }"
        @restaurer="restaurer('titre')"
      >
        <CspInput
          id="a-titre"
          v-model="o.titre"
          :maxlength="limite('titre')"
        />
        <p
          v-if="o.titre.trim()"
          class="message"
        >
          <CspIcon
            name="ri:information-fill"
            :size="16"
          />
          Publié sous la forme : <strong>{{ titreAffiche(o.titre) }}</strong>
        </p>
        <!-- Intitulé suggéré d'après le métier choisi, modifiable (Alice, 10/12/2026) -->
        <p
          v-if="suggestionTitre"
          class="message"
        >
          <CspIcon
            name="ri:information-fill"
            :size="16"
          />
          D'après le métier :
          <button
            type="button"
            class="suggestion__lien"
            @click="o.titre = suggestionTitre"
          >
            utiliser « {{ suggestionTitre }} »
          </button>
        </p>
      </ChampOffre>
    </div>

    <!-- Étape « Le métier » (entonnoir) ; parcours 2 : le métier est dans « Le poste », avant le descriptif
         (Alice, 11/12/2026) -->
    <div
      v-if="partie === 'metier' || (!entonnoir && (partie === 'poste' || partie === ici('poste')))"
      class="groupe"
    >
      <div class="metier">
        <FieldRow
          v-if="partie === 'metier' || partie === ici('poste')"
          :cols="1"
        >
          <ChampSimple
            label="Famille (référentiel RMFP+)"
            obligatoire
            :info="famille ? undefined : 'Vous pouvez aussi commencer par le métier : sa famille se remplira automatiquement.'"
          >
            <div class="sans-label">
              <CspCombobox
                v-model="famille"
                v-model:search-term="rechercheFamille"
                label="Famille"
                :options="OPTIONS_FAMILLE"
                placeholder="Rechercher une famille"
                empty-label="Aucune famille ne correspond"
              />
            </div>
          </ChampSimple>
        </FieldRow>
        <!-- Métier sur une seconde ligne, sous la famille ; les deux champs sur toute la largeur (Alice, 01/12/2026) -->
        <FieldRow
          v-if="partie === 'metier' || partie === ici('poste')"
          :cols="1"
        >
          <ChampOffre
            :offre="o"
            champ="metier"
            label="Métier"
            obligatoire
            for-id="a-metier"
          >
            <div class="sans-label">
              <CspCombobox
                id="a-metier"
                v-model="metierChoisi"
                v-model:search-term="rechercheMetier"
                label="Métier"
                :options="OPTIONS_METIER"
                placeholder="Rechercher un métier"
                empty-label="Aucun métier du RMFP+ ne correspond"
              />
            </div>
          </ChampOffre>
        </FieldRow>
        <ChampOffre
          v-if="partie !== 'demande'"
          :offre="o"
          champ="competences"
          label="Compétences"
          hint="Pré-remplies avec les compétences du métier, modifiables · Niveau attendu facultatif : 1 notions, 2 maîtrise, 3 expertise"
        >
          <!-- Deux affichages à comparer (retour PO, 01/12/2026) : deux colonnes, ou une étiquette de couleur par type -->
          <div
            v-if="optionsCompetences.length && affichageCompetences === 'colonnes'"
            class="competences-colonnes"
          >
            <fieldset
              v-for="col in colonnesCompetences"
              :key="col.type"
              class="competences"
            >
              <legend class="competences__titre">
                {{ col.titre }}
                <span class="competences__nombre">({{ col.liste.filter(c => o.competences.includes(c.value)).length }})</span>
              </legend>
              <div
                v-for="c in col.liste"
                :key="c.value"
                class="competence competence--niveau"
              >
                <CspCheckbox
                  :model-value="o.competences.includes(c.value)"
                  :label="c.label"
                  @update:model-value="(v?: boolean) => cocherCompetence(c.value, Boolean(v))"
                />
                <NiveauCompetence
                  v-if="o.competences.includes(c.value)"
                  :competence="c.label"
                  :model-value="o.niveauxCompetences?.[c.value]"
                  @update:model-value="(n?: number) => choisirNiveau(c.value, n)"
                />
              </div>
              <p
                v-if="!col.liste.length"
                class="competences__aucune"
              >
                Aucune pour ce métier.
              </p>
            </fieldset>
          </div>
          <fieldset
            v-else-if="optionsCompetences.length"
            class="competences"
          >
            <legend class="sr-only">
              Compétences
            </legend>
            <div class="competences__legende">
              <span class="type type--savoir-faire">Savoir-faire</span>
              <span class="type type--connaissance">Connaissance</span>
            </div>
            <div
              v-for="c in optionsCompetences"
              :key="c.value"
              class="competence"
            >
              <CspCheckbox
                :model-value="o.competences.includes(c.value)"
                :label="c.label"
                @update:model-value="(v?: boolean) => cocherCompetence(c.value, Boolean(v))"
              />
              <span
                class="type"
                :class="typeCompetence(c.value) === 'Savoir-faire' ? 'type--savoir-faire' : 'type--connaissance'"
              >{{ typeCompetence(c.value) }}</span>
              <NiveauCompetence
                v-if="o.competences.includes(c.value)"
                class="competence__niveau"
                :competence="c.label"
                :model-value="o.niveauxCompetences?.[c.value]"
                @update:model-value="(n?: number) => choisirNiveau(c.value, n)"
              />
            </div>
          </fieldset>
          <p
            v-else
            class="metier__vide"
          >
            Choisissez un métier pour afficher ses compétences du RMFP+.
          </p>
          <CspButton
            class="ajout"
            label="Ajouter des compétences"
            icon="ri:add-line"
            is-icon-left
            variant="secondary"
            size="sm"
            @click="ouvrirPanneauCompetences"
          />
          <CspDrawer
            v-model:open="panneauCompetences"
            title="Ajouter des compétences du RMFP"
            description="Les compétences déjà choisies sont cochées. Cochez celles à ajouter, décochez celles à retirer."
            size="md"
          >
            <div class="panneau">
              <CspSearchBar
                v-model="rechercheCompetence"
                mode="live"
                label="Rechercher une compétence"
                hide-label
                placeholder="Rechercher une compétence"
              />
              <CspSegmentedControl
                v-model="typePanneau"
                :options="TYPES_PANNEAU"
                legend="Type de compétence"
                hide-legend
                size="sm"
              />
              <p class="panneau__compte">
                {{ competencesPanneau.length }} compétence{{ competencesPanneau.length > 1 ? 's' : '' }} · {{ selection.length }} sélectionnée{{ selection.length > 1 ? 's' : '' }}
              </p>
              <fieldset class="panneau__liste">
                <legend class="sr-only">
                  Compétences du RMFP
                </legend>
                <div
                  v-for="c in competencesPanneau"
                  :key="c"
                  class="competence"
                >
                  <CspCheckbox
                    :model-value="selection.includes(c)"
                    :label="c"
                    @update:model-value="(v?: boolean) => cocherSelection(c, Boolean(v))"
                  />
                  <span class="competence__type">{{ typeCompetence(c) }}</span>
                </div>
                <p
                  v-if="!competencesPanneau.length"
                  class="panneau__vide"
                >
                  Aucune compétence du RMFP ne correspond.
                </p>
              </fieldset>
            </div>
            <template #footer>
              <CspButton
                label="Annuler"
                variant="secondary"
                @click="panneauCompetences = false"
              />
              <CspButton
                label="Valider"
                @click="validerCompetences"
              />
            </template>
          </CspDrawer>
        </ChampOffre>
      </div>
    </div>

    <!-- Descriptif du poste, après le métier dans le parcours 2 (Alice, 11/12/2026) -->
    <div
      v-if="partie === 'poste'"
      class="groupe"
    >
      <ChampOffre
        :offre="o"
        champ="missions"
        label="Descriptif du poste"
        obligatoire
        :hint="entonnoir ? 'Ce qui est propre à ce poste, une mission par ligne, en commençant par un verbe. Les compétences choisies à l\'étape « Le métier » s\'affichent déjà dans l\'annonce : inutile de les répéter.' : 'Une mission par ligne, en commençant par un verbe'"
        for-id="a-missions"
        :repris="repris('missions')"
        :modifie="modifie('missions')"
        :compteur="{ texte: o.missions, max: limite('missions') }"
        @restaurer="restaurer('missions')"
      >
        <EditeurTexte
          id="a-missions"
          v-model="o.missions"
          label="Descriptif du poste"
          :rows="6"
        />
      </ChampOffre>
      <div
        v-if="aMettreEnForme(o.missions)"
        class="outil"
      >
        <CspButton
          label="Mettre en forme (une mission par ligne)"
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:list-unordered"
          is-icon-left
          @click="formater"
        />
      </div>
    </div>

    <!-- Étape « Cadre du recrutement » : Catégorie, Corps puis Grade (le grade dépend du corps, F8) -->
    <div
      v-if="partie === 'cadre' || partie === 'demande'"
      class="groupe"
      :class="{ 'groupe--suite': entonnoir }"
    >
      <h3
        v-if="entonnoir"
        class="groupe__titre"
      >
        Cadre du recrutement
      </h3>
      <!-- Nombre de postes et statut du poste en tête du cadre du recrutement (Alice, 11/12/2026) -->
      <FieldRow
        v-if="partie === ici('cadre')"
        :cols="3"
      >
        <ChampSimple
          label="Nombre de postes"
          obligatoire
          :info="plusieursPostes ? 'Plusieurs postes identiques : même intitulé, mêmes missions. Une seule offre est publiée pour tous ces postes.' : undefined"
        >
          <CspSelect
            v-model="o.nbPostes"
            label="Nombre de postes"
            :options="OPTIONS_POSTES"
          />
        </ChampSimple>
      </FieldRow>
      <FieldRow
        v-if="partie === ici('cadre')"
        :cols="2"
      >
        <ChampSimple
          label="Statut du poste"
          obligatoire
        >
          <CspRadioGroup
            v-model="statutPoste"
            label="Statut du poste"
            name="statut-poste"
            :options="radio(STATUTS_POSTE)"
          />
        </ChampSimple>
        <!-- Variante 1 : le motif de recrutement à côté du statut, plus d'étape à part (Alice, 11/12/2026) -->
        <ChampSimple
          v-if="surPlace"
          label="Motif de recrutement"
          obligatoire
          hint="Non visible des candidats"
        >
          <CspSelect
            v-model="motif"
            label="Motif de recrutement"
            :options="[{ value: 'aucun', label: 'Choisir' }, ...MOTIFS_RECRUTEMENT.map(v => ({ value: v, label: v }))]"
          />
        </ChampSimple>
      </FieldRow>
      <FieldRow
        v-if="partie === ici('cadre') && avecDateVacance(o)"
        :cols="2"
      >
        <!-- Seulement pour un poste vacant ou susceptible de l'être (Alice, 10/12/2026) -->
        <ChampSimple
          v-if="avecDateVacance(o)"
          label="Date de vacance"
          obligatoire
        >
          <ChampDate
            v-model="o.dateVacance"
            label="Date de vacance"
            :disabled="vacanceInconnue"
          />
          <CspCheckbox
            v-if="susceptible"
            v-model="vacanceInconnue"
            class="vacance-inconnue"
            label="Date non connue"
          />
        </ChampSimple>
      </FieldRow>
      <FieldRow
        v-if="partie === ici('cadre') && surPlace && avecAgent"
        :cols="2"
      >
        <ChampSimple
          label="Agent remplacé ou renouvelé"
          hint="Donnée personnelle, non visible des candidats"
        >
          <CspInput
            v-model="o.agentRemplace"
            label="Agent remplacé ou renouvelé"
            placeholder="Prénom et nom"
          />
        </ChampSimple>
        <ChampSimple
          label="Motif de départ"
          hint="Non visible des candidats"
        >
          <CspSelect
            v-model="depart"
            label="Motif de départ"
            :options="[{ value: 'aucun', label: 'Non renseigné' }, ...MOTIFS_DEPART.map(v => ({ value: v, label: v }))]"
          />
        </ChampSimple>
      </FieldRow>
      <template v-if="partie === 'cadre'">
        <ChampSimple
          label="Nature de l'emploi"
          obligatoire
        >
          <CspRadioGroup
            v-model="ouvertA"
            label="Nature de l'emploi"
            name="ouvert-a"
            :options="optionsOuvert"
          />
        </ChampSimple>
        <FieldRow
          v-if="contractuels"
          :cols="2"
        >
          <ChampSimple label="Nature du contrat">
            <CspSelect
              v-model="natureContrat"
              label="Nature du contrat"
              :options="opts(CONTRATS, 'Non renseigné')"
            />
          </ChampSimple>
        </FieldRow>
        <!-- Un champ avec texte d'aide est seul sur sa ligne (retour Alice du 25/11/2026) -->
        <FieldRow
          v-if="contractuels"
          :cols="1"
        >
          <ChampSimple
            label="Fondement juridique du contrat"
            obligatoire
            hint="L'article de loi qui permet de recruter un contractuel sur ce poste"
          >
            <CspSelect
              v-model="fondement"
              label="Fondement juridique du contrat"
              :options="opts(FONDEMENTS, 'Choisir')"
            />
            <p
              v-if="o.fondementJuridique"
              class="message"
            >
              <CspIcon
                name="ri:information-fill"
                :size="16"
              />
              {{ EXPLICATIONS_FONDEMENT[o.fondementJuridique] }}
              <a
                :href="legifrance(o.fondementJuridique)"
                target="_blank"
                rel="noopener"
              >Lire l'article sur Légifrance</a>
            </p>
          </ChampSimple>
        </FieldRow>
      </template>
      <FieldRow
        v-if="partie === ici('cadre')"
        :cols="3"
      >
        <ChampSimple
          label="Catégorie"
          obligatoire
        >
          <CspSelect
            v-model="categorie"
            label="Catégorie"
            :options="opts(CATEGORIES.map(c => `${c}`), 'Choisir')"
          />
        </ChampSimple>
      </FieldRow>
      <template v-if="partie === 'cadre'">
        <FieldRow :cols="2">
          <ChampSimple
            label="Corps"
            :hint="o.categorie ? `Corps de catégorie ${o.categorie} · plusieurs choix possibles` : 'Plusieurs choix possibles'"
          >
            <ChoixMultiple
              v-model="corpsChoisis"
              label="Corps"
              :options="optionsCorps"
              placeholder="Rechercher un corps"
            />
          </ChampSimple>
        </FieldRow>
        <FieldRow :cols="2">
          <ChampSimple
            v-if="corpsChoisis.length"
            label="Grade"
            hint="Grades des corps choisis · plusieurs choix possibles"
          >
            <ChoixMultiple
              v-model="gradesChoisis"
              label="Grade"
              :options="optionsGrades"
              placeholder="Rechercher un grade"
            />
          </ChampSimple>
          <ChampSimple
            v-else
            label="Grade"
            hint="Choisissez d'abord un corps"
          >
            <CspSelect
              model-value="aucun"
              label="Grade"
              :options="[{ value: 'aucun', label: 'Choisissez d\'abord un corps' }]"
              disabled
            />
          </ChampSimple>
        </FieldRow>
        <ChampSimple
          label="Lien vers l'avis de vacance au Journal officiel"
          :erreur="erreurJO"
        >
          <CspInput
            v-model="o.lienJO"
            type="url"
            label="Lien vers l'avis de vacance au Journal officiel"
            placeholder="Ex. : https://www.legifrance.gouv.fr/jorf/id/…"
          />
        </ChampSimple>
      </template>
    </div>

    <!-- Étape « Le profil recherché » (les conditions de travail sont passées à l'étape 5, revue UI du 27/11/2026) -->
    <template v-else-if="partie === 'profil'">
      <div class="groupe">
        <h3 class="groupe__titre">
          Profil recherché
        </h3>
        <ChampOffre
          :offre="o"
          champ="profil"
          label="Descriptif du profil recherché"
          for-id="a-profil"
          :repris="repris('profil')"
          :modifie="modifie('profil')"
          :compteur="{ texte: o.profil, max: limite('profil') }"
          @restaurer="restaurer('profil')"
        >
          <EditeurTexte
            id="a-profil"
            v-model="o.profil"
            label="Profil recherché"
            :rows="3"
          />
        </ChampOffre>
        <!-- Expérience et études chacun sur sa ligne (Alice, 10/12/2026) -->
        <FieldRow :cols="2">
          <ChampSimple label="Niveau d'expérience">
            <CspSelect
              v-model="experience"
              label="Niveau d'expérience"
              :options="opts(EXPERIENCES, 'Non renseigné')"
            />
          </ChampSimple>
        </FieldRow>
        <FieldRow :cols="2">
          <ChampSimple label="Niveau d'études">
            <CspSelect
              v-model="etudes"
              label="Niveau d'études"
              :options="opts(ETUDES, 'Non renseigné')"
            />
          </ChampSimple>
        </FieldRow>
        <!-- Diplôme d'État seul sur sa ligne (retours tests, 09/12/2026) ; source du référentiel indiquée (à confirmer) -->
        <FieldRow :cols="1">
          <ChampSimple
            label="Diplôme d'État requis"
            hint="Pour une profession réglementée · liste issue du répertoire national des certifications professionnelles (RNCP)"
          >
            <CspSelect
              v-model="diplome"
              label="Diplôme d'État requis"
              :options="opts(DIPLOMES_ETAT, 'Aucun')"
            />
          </ChampSimple>
        </FieldRow>
        <FieldRow :cols="2">
          <ChampSimple label="Spécialisation">
            <CspSelect
              v-model="specialisation"
              label="Spécialisation"
              :options="opts(SPECIALISATIONS, 'Non renseigné')"
            />
          </ChampSimple>
        </FieldRow>
        <ChampSimple
          label="Langues"
          info="Pour chaque langue ajoutée, le niveau est obligatoire."
        >
          <div
            v-for="(l, i) in langues"
            :key="i"
            class="langue"
          >
            <CspSelect
              :model-value="l.langue || 'aucun'"
              :label="`Langue ${i + 1}`"
              :options="optionsLangue(l.langue)"
              @update:model-value="(v?: string) => { l.langue = !v || v === 'aucun' ? '' : v; synchroLangues() }"
            />
            <ChampSimple
              label="Niveau"
              obligatoire
              :manquant="manquants.has('Niveau de langue') && Boolean(l.langue.trim()) && !l.niveau ? true : undefined"
            >
              <CspSelect
                :model-value="l.niveau || 'aucun'"
                label="Niveau"
                :options="opts(NIVEAUX_LANGUE, 'Choisir')"
                @update:model-value="(v?: string) => { l.niveau = !v || v === 'aucun' ? '' : v; synchroLangues() }"
              />
            </ChampSimple>
            <CspButton
              label="Retirer"
              variant="tertiary-no-outline"
              size="sm"
              icon="ri:delete-bin-line"
              is-icon-left
              @click="retirerLangue(i)"
            />
          </div>
          <CspButton
            label="Ajouter une langue"
            variant="secondary"
            size="sm"
            icon="ri:add-line"
            is-icon-left
            @click="ajouterLangue"
          />
        </ChampSimple>
      </div>
    </template>

    <!-- Étape 5 « L'environnement de travail » : employeur, lieux, conditions de travail. Ordre « en entonnoir »
         (Alice, 10/12/2026) : les mêmes groupes répartis en trois étapes, organisme, service recruteur, conditions. -->
    <!-- Ordre « en entonnoir » (Alice, 10/12/2026) : « Le cadre du recrutement » commence par le service recruteur
         (placé avant par `order`) et finit par son lieu ; « Le poste » finit par les conditions de travail. -->
    <template v-if="partie === 'lieu' || partie === 'organisme' || (entonnoir && (partie === 'cadre' || partie === 'poste'))">
      <div
        v-if="partie === 'lieu'"
        class="groupe"
      >
        <h3 class="groupe__titre">
          Employeur
        </h3>
        <ChampSimple
          label="Descriptif de l'employeur"
          obligatoire
          :compteur="{ texte: o.descriptifEmployeur, max: limite('descriptifEmployeur') }"
        >
          <EditeurTexte
            v-model="o.descriptifEmployeur"
            label="Descriptif de l'employeur"
            :rows="2"
          />
        </ChampSimple>
      </div>
      <!-- Marque employeur (Alice, 10/12/2026) : présentation rédigée par le superviseur dans les Paramètres de
           l'organisme, reprise telle quelle dans chaque offre ; l'agent ne la modifie pas. -->
      <div
        v-if="partie === 'organisme'"
        class="marque"
      >
        <p class="marque__nom">
          <CspIcon
            name="ri:building-line"
            :size="20"
          />
          {{ nomOrganisme }}
        </p>
        <div
          v-if="presentationOrganisme"
          class="marque__texte"
        >
          <TexteRiche :texte="presentationOrganisme" />
        </div>
        <p
          v-else
          class="marque__vide"
        >
          La présentation de l'organisme n'est pas encore rédigée. Elle s'ajoutera à l'offre dès que le superviseur
          l'aura rédigée.
        </p>
        <!-- Lien vers la page employeur, renseigné par le superviseur avec la présentation (Alice, 10/12/2026) -->
        <p
          v-if="pageEmployeur"
          class="marque__lien"
        >
          <a
            :href="pageEmployeur"
            target="_blank"
            rel="noopener"
          >Voir la page employeur
            <CspIcon
              name="ri:external-link-line"
              :size="14"
            />
          </a>
        </p>
        <p class="marque__source">
          <CspIcon
            name="ri:lock-line"
            :size="14"
          />
          Rédigée par {{ superviseurOrganisme }}, superviseur de l'organisme, dans les Paramètres de l'organisme.
          Reprise dans toutes les offres de l'organisme.
        </p>
      </div>
      <!-- Parcours 2 : « Descriptif du service » retiré de l'environnement de travail (Alice, 10/12/2026) -->
      <div
        v-if="partie === 'cadre'"
        class="groupe groupe--avant"
      >
        <div
          v-if="partie === 'cadre'"
          class="groupe__tete"
        >
          <h3 class="groupe__titre">
            Service recruteur
            <span class="groupe__facultatif">Facultatif</span>
          </h3>
          <p class="groupe__aide">
            Inutile de le remplir si le service qui recrute est l'organisme lui-même.
          </p>
        </div>
        <FieldRow
          v-if="partie === 'cadre'"
          :cols="2"
        >
          <ChampSimple label="Nom du service">
            <CspInput
              v-model="o.service"
              label="Nom du service"
              placeholder="Ex. : Service Aménagement"
            />
          </ChampSimple>
        </FieldRow>
        <ChampOffre
          :offre="o"
          champ="presentation"
          label="Présentation du service"
          hint="L'équipe, ses missions, la façon de travailler"
          for-id="a-presentation"
          :repris="repris('presentation')"
          :modifie="modifie('presentation')"
          :compteur="{ texte: o.presentation, max: limite('presentation') }"
          @restaurer="restaurer('presentation')"
        >
          <EditeurTexte
            id="a-presentation"
            v-model="o.presentation"
            label="Présentation du service"
            :rows="3"
          />
        </ChampOffre>
      </div>
      <div
        v-if="partie === 'lieu' || partie === 'cadre'"
        class="groupe"
        :class="{ 'groupe--lieu-service': partie === 'cadre' }"
      >
        <h3
          v-if="partie !== 'cadre'"
          class="groupe__titre"
        >
          Lieux
        </h3>
        <LieuxPoste
          :offre="o"
          :simple="partie === 'cadre'"
        />
      </div>
      <!-- Lieux d'exercice du poste, comme avant (plusieurs lieux, lieu d'affectation, pas de lieu fixe), dans « Le poste »
           en entonnoir (Alice, 10/12/2026) -->
      <div
        v-if="partie === 'poste'"
        class="groupe"
      >
        <h3 class="groupe__titre">
          Lieu d'exercice
        </h3>
        <LieuxPoste :offre="o" />
      </div>
      <div
        v-if="partie === 'lieu' || partie === 'poste'"
        class="groupe"
      >
        <h3 class="groupe__titre">
          Conditions de travail
        </h3>
        <FieldRow :cols="2">
          <!-- Quotité du poste, à distinguer du temps partiel de l'agent (retours tests, 09/12/2026 ; à valider) -->
          <!-- « Temps partiel » retiré (Alice, 10/12/2026) -->
          <ChampSimple
            label="Quotité du poste"
            obligatoire
          >
            <CspRadioGroup
              v-model="temps"
              label="Quotité du poste"
              name="quotite"
              :options="OPTIONS_QUOTITE"
            />
          </ChampSimple>
          <ChampSimple label="Télétravail">
            <CspSelect
              v-model="teletravail"
              label="Télétravail"
              :options="opts(['Oui', 'Non'], 'Non renseigné')"
            />
          </ChampSimple>
        </FieldRow>
        <!-- Le management, seul sur sa ligne avant les conditions particulières : en entonnoir (Alice, 10/12/2026), puis
             aussi dans le parcours 2, sorti de « Le poste » (Alice, 10/12/2026) -->
        <FieldRow :cols="3">
          <ChampSimple label="Management">
            <CspSelect
              v-model="management"
              label="Management"
              :options="opts(['Oui', 'Non'], 'Non renseigné')"
            />
          </ChampSimple>
        </FieldRow>
        <!-- Exemple et frontière avec « Informations complémentaires » (retours tests, 09/12/2026) -->
        <ChampOffre
          :offre="o"
          champ="conditions"
          label="Conditions particulières"
          hint="Contraintes propres au poste : astreintes, horaires décalés, travail le week-end, déplacements fréquents"
          for-id="a-conditions"
          :compteur="{ texte: o.conditions, max: limite('conditions') }"
        >
          <EditeurTexte
            id="a-conditions"
            v-model="o.conditions"
            label="Conditions particulières"
            :rows="2"
          />
        </ChampOffre>
        <!-- Chaque rémunération selon la nature de l'emploi choisie à l'étape 3 (ticket 2961) -->
        <FieldRow
          v-if="fonctionnaires || contractuels"
          :cols="2"
        >
          <ChampOffre
            v-if="fonctionnaires"
            :offre="o"
            champ="remuneration"
            label="Rémunération des fonctionnaires"
            for-id="a-remu"
          >
            <CspInput
              id="a-remu"
              v-model="o.remuneration"
              placeholder="Ex. : grille indiciaire, selon expérience"
              :maxlength="limite('remuneration')"
            />
          </ChampOffre>
          <ChampSimple
            v-if="contractuels"
            label="Rémunération des contractuels"
          >
            <CspInput
              v-model="o.remunerationContractuels"
              label="Rémunération des contractuels"
              placeholder="Ex. : 2 600 à 3 200 € brut mensuel"
            />
          </ChampSimple>
        </FieldRow>
        <ChampSimple
          label="Informations complémentaires"
          hint="Tout autre élément utile au candidat, hors contraintes du poste : avantages sociaux, accessibilité du poste"
          :compteur="{ texte: o.infosComplementaires, max: limite('infosComplementaires') }"
        >
          <EditeurTexte
            v-model="o.infosComplementaires"
            label="Informations complémentaires"
            placeholder="Ex. : accessibilité du poste aux personnes en situation de handicap, avantages sociaux."
            :rows="2"
          />
        </ChampSimple>
      </div>
    </template>
  </div>
</template>

<style scoped lang="scss">
.marque {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.marque__nom {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: 1.125rem;
  font-weight: 700;
}

.marque__texte {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);

  :deep(p),
  :deep(ul),
  :deep(ol) {
    margin: 0;
  }

  :deep(ul),
  :deep(ol) {
    padding-left: 1.5em;
  }
}

.marque__vide {
  margin: 0;
  font-style: italic;
  color: var(--text-mention-grey);
}

.marque__lien {
  margin: 0;
  font-size: var(--csp-font-size-sm);

  a {
    display: inline-flex;
    align-items: center;
    gap: var(--csp-space-1);
    color: var(--text-action-high-blue-france);
  }
}

.marque__source {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-1);
  margin: 0;
  padding-top: var(--csp-space-3);
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);

  :deep(svg) {
    flex-shrink: 0;
    margin-top: 1px;
  }
}

.message {
  margin: var(--csp-space-2) 0 0;
  font-size: 0.75rem;
  color: var(--text-default-info);

  // L'icône reste sur la ligne du texte (les icônes du kit sont en bloc par défaut).
  > svg {
    display: inline-block;
    margin-right: var(--csp-space-1);
    vertical-align: -3px;
  }

  a {
    margin-left: var(--csp-space-1);
    color: var(--text-action-high-blue-france);
    text-decoration: underline;
  }
}

.postes {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1) var(--csp-space-3);
}

.postes__texte {
  margin: 0;
  font-weight: 600;
}

.postes__aide {
  flex-basis: 100%;
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.vacance-inconnue {
  margin-top: var(--csp-space-2);
}

.competences {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding: 0;
  border: 0;
}

.competence {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-1) var(--csp-space-3);
}

.competence--niveau {
  justify-content: space-between;
  flex-wrap: nowrap;
}

.competence__niveau {
  margin-left: auto;
}

.competences-colonnes {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--csp-space-6);
}

.competences__titre {
  margin-bottom: var(--csp-space-2);
  padding: 0;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.competences__nombre {
  font-weight: 400;
  color: var(--text-mention-grey);
}

.competences__aucune {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.competences__legende {
  display: flex;
  gap: var(--csp-space-2);
  margin-bottom: var(--csp-space-1);
}

// Étiquette de couleur par type de compétence (proto) : couleurs illustratives du DSFR.
.type {
  padding: 0 var(--csp-space-2);
  border-radius: 0.25rem;
  font-size: var(--csp-font-size-xs);
  font-weight: 700;
  line-height: 1.5rem;
}

.type--savoir-faire {
  background: var(--background-contrast-blue-cumulus);
  color: var(--text-label-blue-cumulus);
}

.type--connaissance {
  background: var(--background-contrast-purple-glycine);
  color: var(--text-label-purple-glycine);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

.annonce {
  display: flex;
  flex-direction: column;
  max-width: 60rem;
}

.groupe {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  min-width: 0;

  & + & {
    margin-top: var(--csp-space-8, 2.5rem);
    padding-top: var(--csp-space-6);
    border-top: 1px solid var(--border-default-grey);
  }
}

.suggestion__lien {
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;
}

.groupe--titre {
  order: -2;
}

// Adresse du service, juste sous sa présentation, dans le même bloc « Service recruteur » (Alice, 10/12/2026).
.groupe.groupe--lieu-service {
  order: -1;
  margin-top: var(--csp-space-5);
  padding-top: 0;
  border-top: 0;
}

// Le service recruteur suit visuellement l'intitulé : même séparation que deux groupes qui se suivent.
.groupe--avant {
  order: -1;
  margin-top: var(--csp-space-8, 2.5rem);
  padding-top: var(--csp-space-6);
  border-top: 1px solid var(--border-default-grey);
}

// Le cadre suit visuellement le service recruteur placé avant lui : même séparation que deux groupes qui se suivent.
.groupe--suite {
  margin-top: var(--csp-space-8, 2.5rem);
  padding-top: var(--csp-space-6);
  border-top: 1px solid var(--border-default-grey);
}

.groupe__tete {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
}

.groupe__facultatif {
  margin-left: var(--csp-space-2);
  font-size: var(--csp-font-size-sm);
  font-weight: 400;
  color: var(--text-mention-grey);
}

.groupe__aide {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.groupe__titre {
  margin: 0;
  font-size: 1.125rem;
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.4;
  color: var(--text-title-grey);
}

.mention {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.sans-label :deep(.csp-select-group__label),
.sans-label :deep(.csp-combobox__label),
.sans-label :deep(legend) {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}

.metier {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.ajout {
  align-self: flex-start;
  margin-top: var(--csp-space-3);
}

.panneau {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.panneau__compte,
.panneau__vide {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.panneau__liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  border: 0;
}

.competence__type {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.metier__vide {
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4);
  background: var(--background-alt-grey);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.langue {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 12rem auto;
  gap: var(--csp-space-3);
  align-items: end;
  margin-bottom: var(--csp-space-3);
}

.outil {
  margin: calc(-1 * var(--csp-space-3)) 0 0 calc(-1 * var(--csp-space-2));
}
</style>
