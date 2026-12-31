<script setup lang="ts" generic="TRow extends RowData">
import type {
  Column,
  Row,
  RowData,
  SortingState,
  Updater,
} from '@tanstack/vue-table'
import type {
  CspColumnDef,
  CspTableAlign,
  CspTableCellValue,
  CspTableFeatures,
  CspTableSize,
  CspTableSort,
} from './table'
import {
  createColumnHelper,
  useTable,
} from '@tanstack/vue-table'
import { computed, watch } from 'vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspPagination from '@/components/base/CspPagination/CspPagination.vue'
import { CSP_TABLE_FEATURES, EMPTY_CELL_TEXT, isEmptyCellValue } from './table'

const props = withDefaults(defineProps<{
  rows: TRow[]
  columns: CspColumnDef<TRow>[]
  rowKey: (row: TRow) => string
  caption: string
  selectionMode?: 'none' | 'checkbox' | 'row'
  activationMode?: 'none' | 'row' | 'cell'
  selectedIds?: Set<string>
  currentId?: string
  selectionLabel?: (row: TRow) => string
  size?: CspTableSize
  pageSize?: number
  manual?: boolean
  rowCount?: number
  emptyLabel?: string
}>(), {
  selectionMode: 'none',
  activationMode: 'none',
  size: 'md',
  manual: false,
  emptyLabel: 'Aucun résultat',
})

const emit = defineEmits<{
  toggleRow: [id: string]
  toggleAll: [visibleIds: string[]]
  activate: [id: string]
}>()
const sort = defineModel<CspTableSort | null>('sort', { default: null })
const page = defineModel<number>('page', { default: 1 })

const columnHelper = createColumnHelper<CspTableFeatures, TRow>()

const tableColumns = computed(() =>
  columnHelper.columns(props.columns.map(col =>
    columnHelper.accessor((row: TRow) => col.accessor?.(row) ?? '', {
      id: col.id,
      enableSorting: col.sortable ?? false,
      meta: { align: col.align, width: col.width, minWidth: col.minWidth, wrapHeader: col.wrapHeader, hideHeader: col.hideHeader, label: col.header, cellComponent: col.cellComponent },
    }),
  )),
)

const sortingState = computed<SortingState>(() => (sort.value ? [sort.value] : []))

const effectivePageSize = computed(() => props.pageSize ?? Math.max(props.rows.length, 1))

const paginationState = computed(() => ({
  pageIndex: Math.max(0, (page.value ?? 1) - 1),
  pageSize: effectivePageSize.value,
}))

function resolveUpdater<T>(updater: Updater<T>, previous: T): T {
  return typeof updater === 'function'
    ? (updater as (old: T) => T)(previous)
    : updater
}

const table = useTable<CspTableFeatures, TRow>({
  features: CSP_TABLE_FEATURES,
  get data() {
    return props.rows
  },
  get columns() {
    return tableColumns.value
  },
  state: {
    get sorting() {
      return sortingState.value
    },
    get pagination() {
      return paginationState.value
    },
  },
  getRowId: row => props.rowKey(row),
  autoResetPageIndex: false,
  enableMultiSort: false,
  manualSorting: props.manual,
  manualPagination: props.manual,
  get rowCount() {
    return props.manual ? props.rowCount : undefined
  },
  onSortingChange: (updater) => {
    const next = resolveUpdater(updater, sortingState.value)
    sort.value = next.length ? { id: next[0].id, desc: next[0].desc } : null
  },
  onPaginationChange: (updater) => {
    const next = resolveUpdater(updater, paginationState.value)
    page.value = next.pageIndex + 1
  },
})

const headers = computed(() => table.getHeaderGroups()[0]?.headers ?? [])
const displayRows = computed(() => table.getRowModel().rows)
const visibleIds = computed(() => displayRows.value.map(row => row.id))

const sortedRowIds = computed(() => table.getSortedRowModel().rows.map(row => row.id))

function pageOf(id: string | undefined): number | null {
  const index = id === undefined ? -1 : sortedRowIds.value.indexOf(id)
  return index === -1 ? null : Math.floor(index / effectivePageSize.value) + 1
}

function hasSameRows(ids: string[], previous: string[]): boolean {
  const previousIds = new Set(previous)
  return ids.length === previousIds.size && ids.every(id => previousIds.has(id))
}

watch([sortedRowIds, sort], ([ids, currentSort], [previousIds, previousSort]) => {
  if (props.manual || ids.join() === previousIds.join()) {
    return
  }
  const refreshed = currentSort === previousSort && hasSameRows(ids, previousIds)
  page.value = pageOf(props.currentId) ?? (refreshed ? page.value : 1)
})

watch(() => props.currentId, (id) => {
  const current = pageOf(id)
  if (current !== null) {
    page.value = current
  }
}, { immediate: true })

defineExpose({ sortedRowIds, visibleIds })
const hasRowSelection = computed(() => props.selectionMode === 'row')
const hasSelectionColumn = computed(() => props.selectionMode !== 'none')

const hasRowActivation = computed(
  () => props.activationMode === 'row' && !hasRowSelection.value,
)
const hasCellActivation = computed(() => props.activationMode === 'cell')

const colspan = computed(() => table.getAllLeafColumns().length + (hasSelectionColumn.value ? 1 : 0))

const allVisibleSelected = computed(() => {
  if (!props.selectedIds || visibleIds.value.length === 0) {
    return false
  }
  return visibleIds.value.every(id => props.selectedIds!.has(id))
})

const someVisibleSelected = computed(() => {
  if (!props.selectedIds) {
    return false
  }
  return !allVisibleSelected.value && visibleIds.value.some(id => props.selectedIds!.has(id))
})

const paginationContext = computed(() => {
  const total = props.manual ? (props.rowCount ?? 0) : table.getRowCount()
  const size = effectivePageSize.value
  const current = page.value
  return {
    page: current,
    pageCount: table.getPageCount(),
    pageSize: size,
    total,
    canPrevious: table.getCanPreviousPage(),
    canNext: table.getCanNextPage(),
    range: total === 0
      ? { from: 0, to: 0 }
      : { from: (current - 1) * size + 1, to: Math.min(current * size, total) },
    setPage: (value: number) => table.setPageIndex(value - 1),
    nextPage: () => table.nextPage(),
    previousPage: () => table.previousPage(),
  }
})

function toggleAllVisible(): void {
  emit('toggleAll', visibleIds.value)
}

function toggleRowSelection(id: string): void {
  emit('toggleRow', id)
}

function columnAlign(column: Column<CspTableFeatures, TRow, unknown>): CspTableAlign | undefined {
  return column.columnDef.meta?.align
}

function columnStyle(column: Column<CspTableFeatures, TRow, unknown>): { width?: string, minWidth?: string } {
  const { width, minWidth } = column.columnDef.meta ?? {}
  return { width, minWidth }
}

function columnLabel(column: Column<CspTableFeatures, TRow, unknown>): string {
  return column.columnDef.meta?.label ?? column.id
}

function alignClass(align: CspTableAlign | undefined, base: 'th' | 'td'): string | undefined {
  if (!align || align === 'start') {
    return undefined
  }
  return `csp-table__${base}--${align}`
}

function ariaSort(column: Column<CspTableFeatures, TRow, unknown>): 'ascending' | 'descending' | 'none' {
  const direction = column.getIsSorted()
  if (direction === 'asc') {
    return 'ascending'
  }
  if (direction === 'desc') {
    return 'descending'
  }
  return 'none'
}

function sortIconName(column: Column<CspTableFeatures, TRow, unknown>): string {
  const direction = column.getIsSorted()
  if (direction === 'asc') {
    return 'ri:arrow-up-line'
  }
  if (direction === 'desc') {
    return 'ri:arrow-down-line'
  }
  return 'ri:expand-up-down-line'
}

function isRowSelected(row: Row<CspTableFeatures, TRow>): boolean {
  return props.selectedIds?.has(row.id) ?? false
}

function rowSelectionLabel(row: Row<CspTableFeatures, TRow>): string {
  return props.selectionLabel?.(row.original) ?? 'Sélectionner la ligne'
}

function formatValue(value: CspTableCellValue): string {
  if (isEmptyCellValue(value)) {
    return EMPTY_CELL_TEXT
  }
  return String(value)
}

function onRowClick(row: Row<CspTableFeatures, TRow>): void {
  if (hasRowSelection.value) {
    emit('toggleRow', row.id)
    return
  }
  if (hasRowActivation.value) {
    emit('activate', row.id)
  }
}

function onActivate(id: string): void {
  emit('activate', id)
}
</script>

<template>
  <div
    class="csp-table-wrapper"
    :class="`csp-table-wrapper--${size}`"
  >
    <div
      class="csp-table__scroll"
      tabindex="0"
      role="region"
      :aria-label="caption"
    >
      <table
        class="csp-table"
      >
        <caption class="sr-only csp-table__caption">
          {{ caption }}
        </caption>

        <thead class="csp-table__head">
          <tr>
            <th
              v-if="hasSelectionColumn"
              scope="col"
              class="csp-table__th csp-table__select"
              @click="toggleAllVisible"
            >
              <div
                class="csp-table__checkbox-wrapper"
                @click.stop
              >
                <CspCheckbox
                  variant="checkbox-only"
                  label="Tout sélectionner"
                  :model-value="allVisibleSelected"
                  :indeterminate="someVisibleSelected"
                  @update:model-value="toggleAllVisible"
                />
              </div>
            </th>

            <th
              v-for="header in headers"
              :key="header.id"
              scope="col"
              class="csp-table__th"
              :class="[alignClass(columnAlign(header.column), 'th'), { 'csp-table__th--wrap': header.column.columnDef.meta?.wrapHeader }]"
              :aria-sort="header.column.getCanSort() ? ariaSort(header.column) : undefined"
              :style="columnStyle(header.column)"
            >
              <slot
                :name="`header-${header.column.id}`"
                :column="header.column"
                :label="columnLabel(header.column)"
                :sorted="header.column.getIsSorted()"
                :can-sort="header.column.getCanSort()"
                :toggle-sort="(event: Event) => header.column.getToggleSortingHandler()?.(event)"
              >
                <button
                  v-if="header.column.getCanSort()"
                  type="button"
                  class="csp-table__sort"
                  @click="header.column.getToggleSortingHandler()?.($event)"
                >
                  <span>{{ columnLabel(header.column) }}</span>
                  <CspIcon
                    class="csp-table__sort-icon"
                    :class="{ 'csp-table__sort-icon--inactive': !header.column.getIsSorted() }"
                    :name="sortIconName(header.column)"
                    :size="14"
                  />
                </button>
                <span
                  v-else
                  :class="{ 'sr-only': header.column.columnDef.meta?.hideHeader }"
                >{{ columnLabel(header.column) }}</span>
              </slot>
            </th>
          </tr>
        </thead>

        <tbody class="csp-table__body">
          <tr v-if="displayRows.length === 0">
            <td
              class="csp-table__empty"
              :colspan="colspan"
            >
              <div class="csp-table__empty-content">
                <slot name="empty">
                  {{ emptyLabel }}
                </slot>
              </div>
            </td>
          </tr>

          <tr
            v-for="row in displayRows"
            v-else
            :key="row.id"
            class="csp-table__row"
            :class="{
              'csp-table__row--selected': isRowSelected(row),
              'csp-table__row--selectable': hasRowSelection || hasRowActivation,
              'csp-table__row--current': row.id === currentId,
            }"
            :aria-selected="hasSelectionColumn ? isRowSelected(row) : undefined"
            :aria-current="row.id === currentId ? 'true' : undefined"
            @click="onRowClick(row)"
          >
            <td
              v-if="hasSelectionColumn"
              class="csp-table__td csp-table__select"
              @click.stop="toggleRowSelection(row.id)"
            >
              <div
                class="csp-table__checkbox-wrapper"
                @click.stop
              >
                <CspCheckbox
                  variant="checkbox-only"
                  :label="rowSelectionLabel(row)"
                  :model-value="isRowSelected(row)"
                  @update:model-value="() => toggleRowSelection(row.id)"
                />
              </div>
            </td>

            <td
              v-for="cell in row.getAllCells()"
              :key="cell.id"
              class="csp-table__td"
              :class="alignClass(columnAlign(cell.column), 'td')"
              :style="columnStyle(cell.column)"
            >
              <slot
                :name="`cell-${cell.column.id}`"
                :row="row.original"
                :value="cell.getValue()"
                :activate="hasCellActivation ? () => onActivate(row.id) : undefined"
              >
                <component
                  :is="cell.column.columnDef.meta?.cellComponent"
                  v-if="cell.column.columnDef.meta?.cellComponent"
                  :row="row.original"
                  :value="cell.getValue()"
                  :activate="hasCellActivation ? () => onActivate(row.id) : undefined"
                />
                <template v-else>
                  {{ formatValue(cell.getValue() as CspTableCellValue) }}
                </template>
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div
      v-if="$slots.footer || (pageSize && paginationContext.pageCount > 1)"
      class="csp-table__footer"
    >
      <slot
        name="footer"
        v-bind="paginationContext"
      >
        <div class="csp-table__footer-default">
          <p class="csp-table__footer-info">
            Affichage de {{ paginationContext.range.from }} à {{ paginationContext.range.to }} sur {{ paginationContext.total }}
          </p>
          <CspPagination
            :page="paginationContext.page"
            :page-count="paginationContext.pageCount"
            :show-direction-labels="false"
            :show-first-last="false"
            @update:page="paginationContext.setPage"
          />
        </div>
      </slot>
    </div>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;
@use '@/styles/forced-colors';
@use './table-sizes' as table;

.csp-table-wrapper {
  width: 100%;
  border: 1px solid var(--csp-surface-border-color);
  border-radius: var(--csp-surface-radius);
  background: var(--csp-surface-background);
  overflow: hidden;

  @include table.sizes;
}

.csp-table__scroll {
  position: relative;
  width: 100%;
  overflow-x: auto;
  container-type: inline-size;

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: -2px;
  }
}

.csp-table {
  min-width: 100%;
  table-layout: auto;
  border-collapse: collapse;
  font-size: var(--csp-font-size-base);
}

.csp-table__head {
  background: var(--background-alt-grey);
  border-bottom: 1px solid var(--csp-divider-color);
}

.csp-table__th {
  padding: var(--csp-table-header-padding);
  text-align: left;
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-mention-grey);
  white-space: nowrap;
}

.csp-table__th--center {
  text-align: center;
}

.csp-table__th--wrap {
  white-space: normal;
}

.csp-table__th--end {
  text-align: right;
}

.csp-table__sort {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-space-1);
  padding: 0;
  background: none;
  border: none;
  font: inherit;
  font-weight: var(--csp-font-weight-bold);
  color: inherit;
  text-align: inherit;
  cursor: pointer;

  &:hover {
    color: var(--text-action-high-blue-france);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
    border-radius: 2px;
  }
}

.csp-table__sort-icon {
  flex: 0 0 auto;
  color: var(--text-mention-grey);
}

.csp-table__sort-icon--inactive {
  opacity: 0.4;
}

.csp-table__row {
  height: var(--csp-table-row-height);
  border-bottom: 1px solid var(--csp-divider-color);
  transition: background-color var(--csp-motion-duration-state);

  &:last-child {
    border-bottom: none;
  }
}

.csp-table__row--selectable {
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:active {
    background: var(--background-default-grey-active);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: -2px;
  }
}

.csp-table__row--current {
  outline: 2px solid var(--border-plain-info);
  outline-offset: -2px;

  @include forced-colors.contour(2px, Highlight);
}

.csp-table__row--selected {
  background: var(--background-contrast-blue-france);

  &:hover {
    background: var(--background-contrast-blue-france-hover);
  }

  &:active {
    background: var(--background-contrast-blue-france-active);
  }
}

.csp-table__td {
  padding: var(--csp-table-cell-padding);
  vertical-align: middle;
  color: var(--text-default-grey);
}

.csp-table__td--center {
  text-align: center;
}

.csp-table__td--end {
  text-align: right;
}

.csp-table__select {
  width: 2.75rem;
  cursor: pointer;
}

.csp-table__checkbox-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
}

.csp-table__empty {
  padding: 0;
}

.csp-table__empty-content {
  position: sticky;
  left: 0;
  box-sizing: border-box;
  width: 100cqi;
  padding: var(--csp-space-8) var(--csp-space-3);
  text-align: center;
  color: var(--text-mention-grey);
}

.csp-table__footer {
  padding: var(--csp-table-footer-padding);
  border-top: 1px solid var(--csp-divider-color);
  background: var(--background-alt-grey);
}

.csp-table__footer-default {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);

  @include bp.from(bp.$md) {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
}

.csp-table__footer-info {
  margin: 0;
  font-size: 0.875rem;
  color: var(--text-mention-grey);
}
</style>
