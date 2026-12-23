import type { Activity, ActivityEventName } from '../types'
import type { ActivityLink } from './activityLocation'
import { TAG_CATEGORY_TEXTS } from '@/features/tags/constants/tag'
import { formatPersonName, prepositionOf, quote } from '@/utils/format'
import { CHANGED_FIELD_LABELS, ROLE_LABELS } from '../constants/activity'

export interface ActivityPhrasePart {
  text: string
  strong?: boolean
  link?: ActivityLink
}

export type ActivityContext = 'candidature' | 'recrutement' | 'organisme'

export type MotifRefusLabels = ReadonlyMap<string, string>

type Parts = ActivityPhrasePart[]

type PhraseBuilder = (activity: Activity, context: ActivityContext, motifLabels: MotifRefusLabels) => Parts

function strong(text: string): ActivityPhrasePart {
  return { text, strong: true }
}

function text(value: string): ActivityPhrasePart {
  return { text: value }
}

function linked(value: string, link: ActivityLink | undefined): ActivityPhrasePart {
  return link ? { text: value, strong: true, link } : strong(value)
}

function candidatureLink(activity: Activity, target: 'candidature' | 'documents'): ActivityLink | undefined {
  return activity.object_type === 'candidature' ? { target, candidatureUuid: activity.object_id } : undefined
}

function conversationLink(activity: Activity, conversationUuid: string | undefined): ActivityLink | undefined {
  return activity.object_type === 'candidature' && conversationUuid
    ? { target: 'conversation', candidatureUuid: activity.object_id, conversationUuid }
    : undefined
}

function etapesLink(activity: Activity): ActivityLink | undefined {
  switch (activity.object_type) {
    case 'recrutement':
      return { target: 'recrutementEtapes', recrutementUuid: activity.object_id }
    case 'organisme':
      return { target: 'organismeEtapes' }
    default:
      return undefined
  }
}

function recrutementEtapesLink(activity: Activity): ActivityLink | undefined {
  return activity.object_type === 'recrutement' ? etapesLink(activity) : undefined
}

function tagsLink(activity: Activity): ActivityLink | undefined {
  return activity.object_type === 'organisme' ? { target: 'organismeTags' } : undefined
}

function of(parts: Parts): Parts {
  return [text(prepositionOf(parts[0]?.text ?? '')), ...parts]
}

function named(name: string, fallback: string, link?: ActivityLink): Parts {
  return name ? [linked(name, link)] : [text(fallback)]
}

function candidat(activity: Activity, lineLink?: ActivityLink): Parts {
  const link = lineLink ? undefined : candidatureLink(activity, 'candidature')
  return named(formatPersonName({ prenom: activity.candidat_prenom, nom: activity.candidat_nom }), 'un candidat', link)
}

function membre(activity: Activity): Parts {
  return named(formatPersonName({ prenom: activity.membre_prenom, nom: activity.membre_nom }), 'un membre')
}

function roleLabel(role: string): string {
  return ROLE_LABELS[role] ?? role
}

function quoted(name: string, link?: ActivityLink): Parts {
  return [text('«\u00A0'), linked(name, link), text('\u00A0»')]
}

function aboutCandidat(activity: Activity, context: ActivityContext, preposition: 'à' | 'sur' | 'avec' | 'de' | 'pour', lineLink?: ActivityLink): Parts {
  if (context === 'candidature') {
    return []
  }
  const name = candidat(activity, lineLink)
  return preposition === 'de' ? [text(' '), ...of(name)] : [text(` ${preposition} `), ...name]
}

function inConversation({ conversation_subject: subject }: Activity): Parts {
  return subject ? [text(` dans le fil ${quote(subject)}`)] : []
}

function tagChange(verb: string, activity: Activity, complement: Parts, link?: ActivityLink): Parts {
  const { name } = activity.details
  const tag = name ? [text(`${verb} l'étiquette `), linked(name, link)] : [text(`${verb} une étiquette`)]
  return [...tag, ...complement]
}

function tagRemoval(activity: Activity, context: ActivityContext, complement: Parts): Parts {
  if (activity.details.cause !== 'suppression' || context === 'organisme') {
    return tagChange('a retiré', activity, complement)
  }
  return tagChange('a supprimé', activity, context === 'candidature' ? [text(' de l\'organisme')] : [text(', retirée'), ...complement])
}

function motifLabel(reason: string | undefined, motifLabels: MotifRefusLabels): string | undefined {
  return reason ? motifLabels.get(reason) : undefined
}

function etapeChange(activity: Activity, context: ActivityContext, motifLabels: MotifRefusLabels): Parts {
  const { name, old_name: oldName, rejection_reason: reason } = activity.details
  const motif = motifLabel(reason, motifLabels)
  const subject = context === 'candidature' ? [text('a déplacé la candidature')] : [text('a déplacé '), ...candidat(activity)]
  const origin = oldName ? [text(` ${prepositionOf(oldName)}`), strong(oldName)] : []
  const destination = name ? [text(' vers '), strong(name)] : []
  return [...subject, ...origin, ...destination, ...(motif ? [text(` pour le motif ${quote(motif)}`)] : [])]
}

function motifRefusChange(activity: Activity, context: ActivityContext, motifLabels: MotifRefusLabels): Parts {
  const { rejection_reason: reason, old_rejection_reason: oldReason } = activity.details
  const link = context === 'candidature' ? undefined : candidatureLink(activity, 'candidature')
  const motif = motifLabel(reason, motifLabels)
  const oldMotif = motifLabel(oldReason, motifLabels)
  if (!motif) {
    return [text('a modifié le '), linked('motif de refus', link), ...aboutCandidat(activity, context, 'de', link)]
  }
  const change = oldMotif
    ? [text('a remplacé le '), linked('motif de refus', link), text(` ${quote(oldMotif)} par ${quote(motif)}`)]
    : [text('a choisi le '), linked('motif de refus', link), text(` ${quote(motif)}`)]
  return [...change, ...aboutCandidat(activity, context, 'pour', link)]
}

function noteChange(verb: string): PhraseBuilder {
  return (activity, context) => [
    text(`${verb} une note${activity.details.is_private ? ' personnelle' : ''}`),
    ...aboutCandidat(activity, context, 'sur'),
  ]
}

function noteShared(activity: Activity, context: ActivityContext): Parts {
  if (context === 'candidature') {
    return [text('a passé une note personnelle en note d\'équipe')]
  }
  return [text('a partagé une note'), ...aboutCandidat(activity, context, 'sur'), text(' avec l\'équipe')]
}

function etape(verb: string, link: (activity: Activity) => ActivityLink | undefined = etapesLink): PhraseBuilder {
  return (activity) => {
    const { name } = activity.details
    return name ? [text(`${verb} l'étape `), ...quoted(name, link(activity))] : [text(`${verb} une étape`)]
  }
}

function etapeRenamed(activity: Activity): Parts {
  const { name, old_name: oldName } = activity.details
  if (!name || !oldName) {
    return [text('a renommé une étape')]
  }
  return [text('a renommé l\'étape '), ...quoted(oldName), text(' en '), ...quoted(name, etapesLink(activity))]
}

function membreWithRole(verb: string): PhraseBuilder {
  return (activity) => {
    const { role } = activity.details
    return [text(`${verb} `), ...membre(activity), ...(role ? [text(` comme ${roleLabel(role)}`)] : [])]
  }
}

function membreRoleChange(activity: Activity): Parts {
  const { role, old_role: oldRole } = activity.details
  if (!role) {
    return [text('a modifié le rôle de '), ...membre(activity)]
  }
  if (!oldRole) {
    return [text('a désigné '), ...membre(activity), text(` comme ${roleLabel(role)}`)]
  }
  return [text('a passé '), ...membre(activity), text(` ${prepositionOf(roleLabel(oldRole))}${roleLabel(oldRole)} à ${roleLabel(role)}`)]
}

function tagUpdated(activity: Activity): Parts {
  const { name, old_name: oldName, old_color: oldColor } = activity.details
  if (!name) {
    return [text('a modifié une étiquette')]
  }
  const tag = linked(name, tagsLink(activity))
  if (oldName) {
    return [text('a renommé l\'étiquette '), strong(oldName), text(' en '), tag, ...(oldColor ? [text(' et changé sa couleur')] : [])]
  }
  if (oldColor) {
    return [text('a changé la couleur de l\'étiquette '), tag]
  }
  return [text('a modifié l\'étiquette '), tag]
}

function organismeUpdated({ details: { changed_fields: fields = [] } }: Activity): Parts {
  const labels = fields.map(field => CHANGED_FIELD_LABELS[field]).join(', ')
  return [text(`a modifié l'organisme${labels && `\u00A0: ${labels}`}`)]
}

const PHRASES: Partial<Record<ActivityEventName, PhraseBuilder>> = {
  CandidatureEtapeModifiee: etapeChange,
  MotifRefusModifie: motifRefusChange,
  ConversationCreee: (activity, context) => {
    const { conversation_subject: subject } = activity
    const link = conversationLink(activity, activity.details.id)
    const conversation = subject
      ? [text('a ouvert le '), linked('fil', link), text(` ${quote(subject)}`)]
      : [text(`a ouvert ${context === 'candidature' ? 'le' : 'un'} `), linked('fil de discussion', link)]
    return [...conversation, ...aboutCandidat(activity, context, 'avec', link)]
  },
  MessageCree: (activity, context) => {
    const { related_type, related_id } = activity.details
    const link = conversationLink(activity, related_type === 'conversation' ? related_id : undefined)
    const recipient = activity.actor_type === 'candidat' ? [] : aboutCandidat(activity, context, 'à', link)
    return [text('a envoyé un '), linked('message', link), ...recipient, ...inConversation(activity)]
  },
  NoteAjoutee: noteChange('a ajouté'),
  NoteEditee: noteChange('a modifié'),
  NoteSupprimee: noteChange('a supprimé'),
  NotePartagee: noteShared,
  NoteUnshared: () => [text('a passé une note d\'équipe en note personnelle')],
  DocumentAjoute: (activity, context) => {
    const { document_name: name } = activity
    const link = candidatureLink(activity, 'documents')
    const document = name ? [text('a ajouté le document '), linked(name, link)] : [text('a ajouté un '), linked('document', link)]
    return [...document, ...aboutCandidat(activity, context, 'à', link)]
  },
  CandidatureEtiquettePosee: (activity, context) => tagChange('a ajouté', activity, aboutCandidat(activity, context, 'à')),
  CandidatureEtiquetteRetiree: (activity, context) => tagRemoval(activity, context, aboutCandidat(activity, context, 'de')),
  NoteEtiquettePosee: (activity, context) =>
    tagChange('a ajouté', activity, [text(' à une note'), ...aboutCandidat(activity, context, 'sur')]),
  NoteEtiquetteRetiree: (activity, context) =>
    tagRemoval(activity, context, [text(' d\'une note'), ...aboutCandidat(activity, context, 'sur')]),
  AgentRecrutementAjoute: membreWithRole('a ajouté'),
  AgentRecrutementReintegre: membreWithRole('a réintégré'),
  AgentRecrutementModifie: membreRoleChange,
  AgentRecrutementRoleModifie: membreRoleChange,
  AgentRecrutementRevoque: (activity, context) => {
    const revoked = activity.details.cause === 'revocation' && context === 'recrutement'
    return [text('a retiré '), ...membre(activity), text(revoked ? ' de l\'organisme' : ' de l\'équipe')]
  },
  AgentRecrutementEtiquettePosee: activity => tagChange('a attribué', activity, [text(' à '), ...membre(activity)]),
  AgentRecrutementEtiquetteRetiree: (activity, context) => tagRemoval(activity, context, [text(' '), ...of(membre(activity))]),
  EtapeAjoutee: etape('a ajouté'),
  EtapeSupprimee: etape('a supprimé', recrutementEtapesLink),
  EtapeReordonnee: etape('a déplacé'),
  EtapeRenommee: etapeRenamed,
  RecrutementEtapesReinitialisees: activity => [
    text('a réinitialisé le '),
    linked('processus', etapesLink(activity)),
    ...(activity.recrutement_title ? [] : [text(' du recrutement')]),
  ],
  OrganismeCree: () => [text('a créé l\'organisme')],
  OrganismeModifie: organismeUpdated,
  OrganismeEtapesInitialises: activity => [text('a initialisé les '), linked('étapes de recrutement', etapesLink(activity))],
  AgentOrganismeRoleAttache: (activity) => {
    const { role } = activity.details
    return [text('a ajouté '), ...membre(activity), text(' à l\'organisme'), ...(role ? [text(` comme ${roleLabel(role)}`)] : [])]
  },
  AgentOrganismeRoleModifie: membreRoleChange,
  AgentOrganismeRoleRevoque: activity => [text('a révoqué '), ...membre(activity)],
  TagCree: (activity) => {
    const { category } = activity.details
    return tagChange('a créé', activity, category ? [text(` (${TAG_CATEGORY_TEXTS[category].title})`)] : [], tagsLink(activity))
  },
  TagModifie: tagUpdated,
  TagSupprime: activity => tagChange('a supprimé', activity, []),
}

const EVENTS_OF_THE_RECRUTEMENT = new Set<ActivityEventName>(['AgentRecrutementRevoque', 'RecrutementEtapesReinitialisees'])

function inRecrutement({ event_name: event, object_id: recrutementUuid, recrutement_title: title }: Activity): Parts {
  if (!title) {
    return []
  }
  const preposition = EVENTS_OF_THE_RECRUTEMENT.has(event) ? 'du' : 'dans le'
  return [text(` ${preposition} recrutement `), linked(title, { target: 'recrutement', recrutementUuid })]
}

export function activityPhrase(activity: Activity, context: ActivityContext, motifLabels: MotifRefusLabels): Parts | null {
  const line = PHRASES[activity.event_name]?.(activity, context, motifLabels)
  return line ? [...line, ...inRecrutement(activity)] : null
}
