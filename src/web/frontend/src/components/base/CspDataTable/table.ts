import type { RowData } from '@tanstack/vue-table'
import type { Component } from 'vue'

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

declare module '@tanstack/vue-table' {
  interface ColumnMeta<TData extends RowData, TValue> {
    _row?: TData
    _value?: TValue
    align?: CspTableAlign
    width?: string
    minWidth?: string
    wrapHeader?: boolean
    hideHeader?: boolean
    label?: string
    cellComponent?: Component
  }
}
