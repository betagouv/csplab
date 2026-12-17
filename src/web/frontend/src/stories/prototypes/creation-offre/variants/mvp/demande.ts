// La demande d'autorisation d'une offre, partagée par le panneau du formulaire, l'onglet « Autorisation de recrutement »
// et les bandeaux (Alice, 16/12/2026) : les champs du socle avec leur valeur, ce qui manque, l'envoi.
import type { Ref } from 'vue'
import type { Offre } from './store'
import { computed, nextTick } from 'vue'
import { champsSocle, manquesAnnonce } from './aide'
import { ETAPES_OFFRE } from './etapes'
import { useNav } from './nav'
import { champsACorriger, corrections, demanderValidation, metier, sauvegarder } from './store'

const date = (d: string) => (/^\d{4}-\d{2}-\d{2}$/.test(d) ? d.split('-').reverse().join('/') : d)
function valeur(o: Offre, label: string): string {
  switch (label) {
    case 'Intitulé de l\'offre': return o.titre
    case 'Catégorie': return o.categorie
    case 'Métier': return metier(o.metier)?.libelle ?? ''
    case 'Statut du poste': return o.statutPoste
    case 'Date de vacance': return o.dateVacanceInconnue ? 'Non connue' : date(o.dateVacance)
    case 'Nombre de postes': return o.nbPostes
    case 'Motif de recrutement': return o.motifRecrutement
    default: return ''
  }
}
const s = (n: number) => (n > 1 ? 's' : '')

export function useDemande(o: Ref<Offre>) {
  const { notifier } = useNav()
  const aDemander = computed(() => o.value.etat === 'brouillon' && o.value.validationEtat === 'non_demandee')
  const aCorriger = computed(() => champsACorriger(o.value))
  const champs = computed(() => champsSocle(o.value).map((c) => {
    const correction = aDemander.value ? corrections(o.value).find(x => x.label === c.label) : undefined
    return { ...c, valeur: valeur(o.value, c.label), correction, corriger: aCorriger.value.includes(c.label), etape: ETAPES_OFFRE.find(e => e.id === c.partie)?.titre ?? '' }
  }))
  const remplis = computed(() => champs.value.filter(c => c.ok).length)
  const complet = computed(() => remplis.value === champs.value.length)
  const manquants = computed(() => champs.value.filter(c => !c.ok).map(c => c.label))
  const restants = computed(() => manquesAnnonce(o.value).length)
  const libelleEnvoi = computed(() => (o.value.correction ? 'Renvoyer la demande' : 'Envoyer la demande'))
  /** Phrase à côté du bouton d'envoi : ce qui manque, ou le choix qui reste. */
  const etatEnvoi = computed(() => {
    const n = champs.value.length - remplis.value
    return aCorriger.value.length
      ? `À corriger avant de renvoyer la demande : ${aCorriger.value.join(', ').toLowerCase()}.`
      : !complet.value
          ? `Encore ${n} information${s(n)} à remplir pour envoyer la demande.`
          : restants.value
            ? `Vous pouvez envoyer la demande maintenant, ou finir l'annonce d'abord (${restants.value} champ${s(restants.value)} obligatoire${s(restants.value)} pour publier).`
            : 'Tout est prêt : vous pouvez envoyer la demande.'
  })
  function envoyer() {
    demanderValidation(o.value)
    sauvegarder()
    notifier('Demande envoyée. Les valideurs sont prévenus.')
  }
  return { aDemander, aCorriger, champs, remplis, complet, manquants, restants, libelleEnvoi, etatEnvoi, envoyer }
}

/** Fait défiler jusqu'à un champ, le signale un instant et y place le curseur. */
export async function allerAuChamp(racine: string, label: string) {
  await nextTick()
  await nextTick()
  const champ = [...document.querySelectorAll<HTMLElement>(`${racine} .champ`)]
    .find(c => c.querySelector('.champ__label')?.textContent?.trim().startsWith(label))
  if (!champ) {
    return
  }
  champ.scrollIntoView({ behavior: 'smooth', block: 'center' })
  champ.animate([{ backgroundColor: 'var(--background-alt-blue-france)' }, { backgroundColor: 'transparent' }], { duration: 1800, easing: 'ease-out' })
  champ.querySelector<HTMLElement>('input:not([type="hidden"]), textarea, select, [role="combobox"], button[role="radio"], [role="radio"]')?.focus({ preventScroll: true })
}
