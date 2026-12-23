import type { components } from '@/types/api'

export type Activity = components['schemas']['AuditLog']

export type ActivityEventName = Activity['event_name']

export type PaginatedActivityList = components['schemas']['PaginatedAuditLogList']
