import type { Activity, ActivityEventName } from '../types'
import type { ActivityLink } from './activityLocation'
import { formatPersonName } from '@/utils/format'
import { ROLE_LABELS } from '../constants/activity'

export interface ActivityPhrasePart {
  text: string
  strong?: boolean
  link?: ActivityLink
}

export type ActivityContext = 'candidature' | 'recrutement' | 'organisme'

type Parts = ActivityPhrasePart[]

type PhraseBuilder = (activity: Activity, context: ActivityContext) => Parts

const CAUSE_LABELS = {
  suppression: 'étiquette supprimée',
  revocation: 'compte révoqué',
} as const satisfies Record<NonNullable<Activity['details']['cause']>, string>

function startsWithVowel(word: string): boolean {
  return /^[aeiouàâäéèêëîïôöùûü]/i.test(word)
}

function preposition(name: string): string {
  return startsWithVowel(name) ? 'd\'' : 'de '
}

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

function of(parts: Parts): Parts {
  return [text(preposition(parts[0]?.text ?? '')), ...parts]
}

function named(name: string, fallback: string): Parts {
  return name ? [strong(name)] : [text(fallback)]
}

function candidat(activity: Activity): Parts {
  return named(formatPersonName({ prenom: activity.candidat_prenom, nom: activity.candidat_nom }), 'le candidat')
}

function membre(activity: Activity): Parts {
  return named(formatPersonName({ prenom: activity.membre_prenom, nom: activity.membre_nom }), 'un membre')
}

function roleLabel(role: string): string {
  return ROLE_LABELS[role] ?? role
}

function quoted(name: string): Parts {
  return [text('« '), strong(name), text(' »')]
}

function aboutCandidat(activity: Activity, context: ActivityContext, link: 'à' | 'sur' | 'avec' | 'de'): Parts {
  if (context === 'candidature') {
    return []
  }
  return link === 'de' ? [text(' '), ...of(candidat(activity))] : [text(` ${link} `), ...candidat(activity)]
}

function causeParts(activity: Activity): Parts {
  const { cause } = activity.details
  return cause ? [text(` — ${CAUSE_LABELS[cause]}`)] : []
}

function tagChange(verb: string, activity: Activity, complement: Parts): Parts {
  const { name } = activity.details
  const tag = name ? [text(`${verb} l'étiquette `), strong(name)] : [text(`${verb} une étiquette`)]
  return [...tag, ...complement, ...causeParts(activity)]
}

function etapeChange(activity: Activity, context: ActivityContext): Parts {
  const { name, old_name: oldName } = activity.details
  const subject = context === 'candidature' ? [text('a déplacé la candidature')] : [text('a déplacé '), ...candidat(activity)]
  const origin = oldName ? [text(` ${preposition(oldName)}`), strong(oldName)] : []
  const destination = name ? [text(' vers '), strong(name)] : []
  return [...subject, ...origin, ...destination]
}

function noteChange(verb: string): PhraseBuilder {
  return (activity, context) => [text(`${verb} une note`), ...aboutCandidat(activity, context, 'sur')]
}

function noteShared(activity: Activity, context: ActivityContext): Parts {
  if (context === 'candidature') {
    return [text('a passé une note personnelle en note d\'équipe')]
  }
  return [text('a partagé une note'), ...aboutCandidat(activity, context, 'sur'), text(' avec l\'équipe')]
}

function etape(verb: string): PhraseBuilder {
  return ({ details: { name } }) => name ? [text(`${verb} l'étape `), ...quoted(name)] : [text(`${verb} une étape`)]
}

function etapeRenamed({ details: { name, old_name: oldName } }: Activity): Parts {
  if (!name || !oldName) {
    return [text('a renommé une étape')]
  }
  return [text('a renommé l\'étape '), ...quoted(oldName), text(' en '), ...quoted(name)]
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
  return [text('a passé '), ...membre(activity), text(` ${preposition(roleLabel(oldRole))}${roleLabel(oldRole)} à ${roleLabel(role)}`)]
}

function tagUpdated({ details: { name, old_name: oldName, old_color: oldColor } }: Activity): Parts {
  if (!name) {
    return [text('a modifié une étiquette')]
  }
  if (oldName) {
    return [text('a renommé l\'étiquette '), strong(oldName), text(' en '), strong(name), ...(oldColor ? [text(' et changé sa couleur')] : [])]
  }
  if (oldColor) {
    return [text('a changé la couleur de l\'étiquette '), strong(name)]
  }
  return [text('a modifié l\'étiquette '), strong(name)]
}

const PHRASES: Partial<Record<ActivityEventName, PhraseBuilder>> = {
  CandidatureEtapeModifiee: etapeChange,
  MotifRefusModifie: (activity, context) => context === 'candidature'
    ? [text('a modifié le '), strong('motif de refus')]
    : [text('a modifié le '), linked('motif de refus', candidatureLink(activity, 'candidature')), ...aboutCandidat(activity, context, 'de')],
  ConversationCreee: (activity, context) => {
    const fil = linked('fil de discussion', conversationLink(activity, activity.details.id))
    return context === 'candidature'
      ? [text('a ouvert le '), fil]
      : [text('a ouvert un '), fil, ...aboutCandidat(activity, context, 'avec')]
  },
  MessageCree: (activity, context) => {
    const { related_type, related_id } = activity.details
    const conversation = related_type === 'conversation' ? related_id : undefined
    return [text('a envoyé un '), linked('message', conversationLink(activity, conversation)), ...aboutCandidat(activity, context, 'à')]
  },
  NoteAjoutee: noteChange('a ajouté'),
  NoteEditee: noteChange('a modifié'),
  NoteSupprimee: noteChange('a supprimé'),
  NotePartagee: noteShared,
  DocumentAjoute: (activity, context) => [text('a ajouté un '), linked('document', candidatureLink(activity, 'documents')), ...aboutCandidat(activity, context, 'à')],
  CandidatureEtiquettePosee: (activity, context) => tagChange('a ajouté', activity, aboutCandidat(activity, context, 'à')),
  CandidatureEtiquetteRetiree: (activity, context) => tagChange('a retiré', activity, aboutCandidat(activity, context, 'de')),
  NoteEtiquettePosee: (activity, context) =>
    tagChange('a ajouté', activity, [text(' à une note'), ...aboutCandidat(activity, context, 'sur')]),
  NoteEtiquetteRetiree: (activity, context) =>
    tagChange('a retiré', activity, [text(' d\'une note'), ...aboutCandidat(activity, context, 'sur')]),
  AgentRecrutementAjoute: membreWithRole('a ajouté'),
  AgentRecrutementReintegre: membreWithRole('a réintégré'),
  AgentRecrutementModifie: membreRoleChange,
  AgentRecrutementRoleModifie: membreRoleChange,
  AgentRecrutementRevoque: activity => [text('a retiré '), ...membre(activity), text(' de l\'équipe'), ...causeParts(activity)],
  AgentRecrutementEtiquettePosee: activity => tagChange('a attribué', activity, [text(' à '), ...membre(activity)]),
  AgentRecrutementEtiquetteRetiree: activity => tagChange('a retiré', activity, [text(' '), ...of(membre(activity))]),
  EtapeAjoutee: etape('a ajouté'),
  EtapeSupprimee: etape('a supprimé'),
  EtapeReordonnee: etape('a déplacé'),
  EtapeRenommee: etapeRenamed,
  RecrutementEtapesReinitialisees: () => [text('a réinitialisé le processus du recrutement')],
  OrganismeCree: () => [text('a créé l\'organisme')],
  OrganismeModifie: () => [text('a modifié l\'organisme')],
  OrganismeEtapesInitialises: () => [text('a initialisé les étapes de recrutement')],
  AgentOrganismeRoleAttache: (activity) => {
    const { role } = activity.details
    return [text('a ajouté '), ...membre(activity), text(' à l\'organisme'), ...(role ? [text(` comme ${roleLabel(role)}`)] : [])]
  },
  AgentOrganismeRoleModifie: membreRoleChange,
  AgentOrganismeRoleRevoque: activity => [text('a révoqué '), ...membre(activity)],
  TagCree: activity => tagChange('a créé', activity, []),
  TagModifie: tagUpdated,
  TagSupprime: activity => tagChange('a supprimé', activity, []),
}

export function activityPhrase(activity: Activity, context: ActivityContext): Parts | null {
  return PHRASES[activity.event_name]?.(activity, context) ?? null
}
