import type { EntryKey } from '@pinia/colada'

function listKey(key: EntryKey): string {
  return JSON.stringify(key.slice(0, -1))
}

export function isPageOfSameList(key: EntryKey, previousKey: EntryKey | undefined): boolean {
  return previousKey !== undefined && listKey(previousKey) === listKey(key)
}
