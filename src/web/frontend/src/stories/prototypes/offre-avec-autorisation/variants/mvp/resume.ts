// Lecture d'une étape dans un bloc de la page de l'offre : chaque champ avec sa valeur, ou « Non renseigné ».
// `obligatoire` signale un champ obligatoire encore vide (affiché « À renseigner »).

import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { champsObligatoires } from './aide'
import { ordreEtapes, placementSocle } from './etapes'
import { dateLongue, db, metier, niveauCompetence, PIECES, SITES_PARTENAIRES, SUPPORT_MAITRE, teletravailOuiNon, TEMPS_TRAVAIL, typeCompetence } from './store'

export interface LigneResume {
  label: string
  valeur?: string
  liste?: string[]
  long?: boolean
  manque?: boolean
}

const EXIGENCES: Record<string, string> = { non: 'Non demandé', facultatif: 'Facultatif', obligatoire: 'Obligatoire' }

function nature(o: Offre) {
  if (o.ouvertA.length === 2) {
    return 'Fonctionnaires et contractuels'
  }
  return o.ouvertA[0] === 'titulaire' ? 'Fonctionnaires uniquement' : o.ouvertA[0] === 'contractuel' ? 'Contractuels uniquement' : ''
}

export function resume(o: Offre, partie: PartieOffre): LigneResume[] {
  const manquants = new Set(champsObligatoires(o).filter(c => c.partie === partie && !c.ok).map(c => c.label))
  const l = (label: string, valeur?: string, extra: Partial<LigneResume> = {}, cle = label): LigneResume =>
    ({ label, valeur: valeur?.trim() || undefined, manque: manquants.has(cle), ...extra })
  const contractuels = o.ouvertA.includes('contractuel')
  const entonnoir = ordreEtapes.valeur === 'entonnoir'
  const lignesMetier = (): LigneResume[] => {
    const m = metier(o.metier)
    return [
      l('Métier', m ? `${m.libelle} — ${m.domaine}` : ''),
      { label: 'Compétences', liste: o.competences.map(c => [c, typeCompetence(c).toLowerCase(), o.niveauxCompetences?.[c] && `niveau ${o.niveauxCompetences[c]} (${niveauCompetence(o.niveauxCompetences[c])?.toLowerCase()})`].filter(Boolean).join(' · ')) },
    ]
  }
  const lignesOrganisme = () => [
    entonnoir
      ? l('Présentation de l\'organisme', db.organisme.presentation, { long: true })
      : l('Descriptif de l\'employeur', o.descriptifEmployeur, { long: true }),
    ...(entonnoir ? [l('Page employeur', db.organisme.pageEmployeur)] : []),
  ]
  const lignesService = () => [
    ...(entonnoir ? [l('Nom du service', o.service)] : []),
    // Parcours 2 : descriptif du service retiré (Alice, 10/12/2026) ; l'entonnoir garde la présentation du service.
    ...(entonnoir ? [l('Présentation du service', o.presentation, { long: true })] : []),
    o.sansLieuFixe
      ? l('Lieux', 'Pas de lieu fixe')
      : { label: 'Lieux', liste: (o.lieux ?? []).map(x => [x.adresse, x.affectation].filter(Boolean).join(' · ')), manque: manquants.has('Lieu (adresse géolocalisée)') },
  ]
  // Conditions de travail : à l'étape 5 depuis la revue UI du 27/11/2026.
  const lignesConditions = () => [
    l('Quotité du poste', TEMPS_TRAVAIL.find(t => t.value === o.tempsTravail)?.label),
    l('Télétravail', teletravailOuiNon(o.teletravail)),
    // Management dans les conditions de travail, dans les deux parcours (Alice, 10/12/2026).
    l('Management', o.management),
    l('Conditions particulières', o.conditions, { long: true }),
    l('Rémunération des fonctionnaires', o.remuneration),
    ...(contractuels ? [l('Rémunération des contractuels', o.remunerationContractuels)] : []),
    l('Informations complémentaires', o.infosComplementaires, { long: true }),
  ]
  const vacance = l('Date de vacance', o.dateVacanceInconnue ? 'Non connue' : /^\d{4}-\d{2}-\d{2}$/.test(o.dateVacance) ? o.dateVacance.split('-').reverse().join('-') : o.dateVacance)
  // Variante 2 : les champs du socle sont dans le bloc « Le recrutement à autoriser » (Alice, 11/12/2026).
  const enTete = placementSocle.valeur === 'en_tete'
  const m = metier(o.metier)
  const lignesInternes = () => [
    l('Motif de recrutement', o.motifRecrutement),
    ...(['Remplacement', 'Renouvellement'].includes(o.motifRecrutement) ? [l('Agent remplacé ou renouvelé', o.agentRemplace), l('Motif de départ', o.motifDepart)] : []),
    l('Code poste', o.codePoste),
    l('Groupe RIFSEEP', o.groupeRifseep),
    l('Cycle de travail', o.cycleTravail),
  ]
  switch (partie) {
    case 'demande':
      return [
        l('Intitulé de l\'offre', o.titre),
        l('Métier', m ? `${m.libelle} — ${m.domaine}` : ''),
        l('Nombre de postes', o.nbPostes),
        l('Statut du poste', o.statutPoste),
        vacance,
        l('Catégorie', o.categorie),
        ...lignesInternes(),
      ]
    case 'interne':
      return lignesInternes()
    case 'poste':
      return [
        // Entonnoir : intitulé et nombre de postes dans le cadre du recrutement (Alice, 10/12/2026).
        // Parcours 2 : le métier avant le descriptif (Alice, 11/12/2026).
        ...(entonnoir ? [] : enTete ? lignesMetier().slice(1) : [l('Intitulé de l\'offre', o.titre), ...lignesMetier()]),
        l('Descriptif du poste', o.missions, { long: true }),
        // Entonnoir : les conditions de travail sont dans « Le poste » (Alice, 10/12/2026).
        ...(entonnoir ? [lignesService()[2]!, ...lignesConditions()] : []),
      ]
    case 'metier':
      return lignesMetier()
    case 'cadre':
      return [
        // Entonnoir : intitulé, puis service recruteur avant le cadre, son lieu après (Alice, 10/12/2026).
        ...(entonnoir ? [l('Intitulé de l\'offre', o.titre), ...lignesService().slice(0, 2)] : []),
        // Nombre de postes et statut en tête du cadre (Alice, 11/12/2026).
        ...(enTete ? [] : [l('Nombre de postes', o.nbPostes), l('Statut du poste', o.statutPoste), vacance]),
        l('Nature de l\'emploi', nature(o)),
        ...(contractuels ? [l('Nature du contrat', o.natureContrat), l('Fondement juridique du contrat', o.fondementJuridique)] : []),
        ...(enTete ? [] : [l('Catégorie', o.categorie)]),
        l('Corps', o.corps),
        l('Grade', o.grade),
        l('Avis de vacance au Journal officiel', o.lienJO),
        ...(entonnoir ? [l('Adresse du service', o.adresseService?.adresse)] : []),
        // Variante 1 : motif et références du poste à la fin du cadre, jamais publiés (Alice, 11/12/2026).
        ...(enTete ? [] : lignesInternes()),
      ]
    case 'profil':
      return [
        l('Profil recherché', o.profil, { long: true }),
        l('Niveau d\'expérience', o.niveauExperience),
        l('Niveau d\'études', o.niveauEtudes),
        l('Diplôme d\'État requis', o.diplomeEtat),
        l('Spécialisation', o.specialisation),
        l('Langues', o.langues, {}, 'Niveau de langue'),
      ]
    // Ordre « en entonnoir » (Alice, 10/12/2026) : l'étape « lieu » est répartie entre organisme, service et conditions.
    case 'lieu':
      return [...lignesOrganisme(), ...lignesService(), ...lignesConditions()]
    case 'organisme':
      return lignesOrganisme()
    case 'formulaire':
      return [
        ...(o.modeCandidature === 'ats' ? [] : [l('Candidatures', 'Gérées hors de l\'ATS (voir « Diffusion »)')]),
        l('Question RQTH (oui / non)', o.questionsFixes?.rqth === true ? 'Posée' : 'Non posée'),
        l('Question fonctionnaire (oui / non)', o.questionsFixes?.fonctionnaire === true ? 'Posée' : 'Non posée'),
        { label: 'Questions aux candidats', liste: o.questions.filter(q => q.trim()) },
      ]
    case 'documents':
      return PIECES.map(p => l(p.label, EXIGENCES[o.pieces[p.id]]))
    case 'publication':
      return [l('Date de fin de publication', dateLongue(o.dateFin)), l('Recrutement urgent', o.urgence ? 'Oui' : '')]
    case 'diffusion': {
      const partenaires = SITES_PARTENAIRES.filter(c => o.canaux.includes(c.id)).map(c => c.nom)
      return [
        // Seules les offres téléversées sont gérées hors ATS (retour PO, 27/11/2026).
        ...(o.modeCandidature === 'ats' ? [] : [l('Candidatures', 'Gérées hors de l\'ATS')]),
        ...(o.modeCandidature === 'externe' ? [l('Lien pour postuler', o.urlCandidature)] : []),
        ...(o.modeCandidature === 'courriel' ? [l('Adresse électronique pour postuler', o.courrielCandidature)] : []),
        { label: 'Sites de diffusion', liste: [SUPPORT_MAITRE.nom, ...(o.diffusion === 'multi' ? partenaires : [])] },
      ]
    }
  }
}
