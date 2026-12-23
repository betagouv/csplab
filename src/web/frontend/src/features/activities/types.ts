import type { components, operations } from '@/types/api'

export type Activity = components['schemas']['AuditLog']

export type ActivityEventName = Activity['event_name']

export type ActivityChangedField = NonNullable<Activity['details']['changed_fields']>[number]

export type ActivityEventType = NonNullable<NonNullable<operations['recruteur_organismes_recrutements_logs_list']['parameters']['query']>['event_type']>[number]

export interface ActivityPageParams {
  page: number
  eventTypes: ActivityEventType[]
}

export type PaginatedActivityList = components['schemas']['PaginatedAuditLogList']
