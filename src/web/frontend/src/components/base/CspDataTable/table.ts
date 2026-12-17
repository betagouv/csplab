import type { Component } from 'vue'
import {
  createPaginatedRowModel,
  createSortedRowModel,
  metaHelper,
  rowPaginationFeature,
  rowSortingFeature,
  sortFn_alphanumeric,
  sortFn_text,
  tableFeatures,
} from '@tanstack/vue-table'

export const TABLE_PAGE_SIZE = 25

export type CspTableAlign = 'start' | 'center' | 'end'

export type CspTableSize = 'sm' | 'md' | 'lg'

export type CspTableCellValue = string | number | null | undefined

export const EMPTY_CELL_TEXT = '-'

export function isEmptyCellValue(value: CspTableCellValue): boolean {
  return value === null || value === undefined || value === ''
}

export interface CspTableSort {
  id: string
  desc: boolean
}

export interface CspColumnDef<TRow> {
  id: string
  header: string
  sortable?: boolean
  align?: CspTableAlign
  width?: string
  minWidth?: string
  wrapHeader?: boolean
  hideHeader?: boolean
  accessor?: (row: TRow) => CspTableCellValue
  cellComponent?: Component
}

export interface CspColumnMeta {
  align?: CspTableAlign
  width?: string
  minWidth?: string
  wrapHeader?: boolean
  hideHeader?: boolean
  label?: string
  cellComponent?: Component
}

export const CSP_TABLE_FEATURES = tableFeatures({
  rowSortingFeature,
  rowPaginationFeature,
  sortedRowModel: createSortedRowModel(),
  paginatedRowModel: createPaginatedRowModel(),
  sortFns: { alphanumeric: sortFn_alphanumeric, text: sortFn_text },
  columnMeta: metaHelper<CspColumnMeta>(),
})

export type CspTableFeatures = typeof CSP_TABLE_FEATURES
