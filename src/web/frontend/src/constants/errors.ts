import type { ApiErrorCode } from '@/api/errors'

export const UNEXPECTED_ERROR_TEXT = 'Une erreur inattendue est survenue. Réessayez dans quelques instants.'

export const NETWORK_ERROR_TEXT = 'Vérifiez votre connexion, puis réessayez.'

const SESSION_EXPIRED_TEXT = 'Votre session a expiré. Rechargez la page, puis réessayez.'

export const ERROR_TEXTS: Record<ApiErrorCode, string> = {
  invalid: 'Certaines informations saisies ne sont pas valides.',
  not_authenticated: SESSION_EXPIRED_TEXT,
  authentication_failed: SESSION_EXPIRED_TEXT,
  csrf_failed: SESSION_EXPIRED_TEXT,
  permission_denied: 'Vous n\'avez pas les droits pour effectuer cette action.',
  not_found: 'Cet élément n\'existe pas ou n\'est plus accessible.',
  throttled: 'Trop de demandes en peu de temps. Réessayez dans quelques instants.',
  unsupported_media_type: 'Ce format de fichier n\'est pas pris en charge.',
  method_not_allowed: UNEXPECTED_ERROR_TEXT,
  not_acceptable: UNEXPECTED_ERROR_TEXT,
  parse_error: UNEXPECTED_ERROR_TEXT,
  server_error: UNEXPECTED_ERROR_TEXT,
  error: UNEXPECTED_ERROR_TEXT,
  siret_already_exists: 'Ce SIRET est déjà utilisé par un autre organisme.',
  agent_already_attached: 'Cet utilisateur est déjà rattaché à l\'organisme.',
  agent_revoked: 'Cet utilisateur a été retiré de l\'organisme.',
  own_role_not_modifiable: 'Vous ne pouvez pas modifier votre propre rôle. Adressez-vous à un autre superviseur.',
  etape_name_already_used: 'Une étape portant ce nom existe déjà dans le processus.',
  invalid_etapes_configuration: 'Cette organisation des étapes n\'est pas autorisée. Rechargez la page, puis réessayez.',
  etape_has_candidatures: 'Une étape à supprimer contient encore des candidatures.',
  unknown_etape: 'Cette étape n\'existe pas dans ce recrutement.',
  motif_refus_required: 'Un motif de refus est obligatoire pour cette étape.',
  tag_already_assigned: 'Cette étiquette est déjà posée.',
  tag_already_exists: 'Une étiquette portant ce nom existe déjà dans cette catégorie.',
  agent_already_tagged: 'Ce membre porte déjà une étiquette.',
  candidature_not_refused: 'Cette candidature n\'est pas refusée.',
}
