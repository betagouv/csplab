import type { InjectionKey, MaybeRefOrGetter } from 'vue'
import { computed, inject, provide, toValue } from 'vue'
import { findCandidaturePosition } from '../utils/position'
import { useCandidaturePanelRoutes } from './useCandidaturePanelRoutes'

type CandidatureSequence = (candidatureUuid: string) => string[]

const KEY: InjectionKey<CandidatureSequence> = Symbol('candidature-sequence')

export function provideCandidatureSequence(sequenceOf: CandidatureSequence): void {
  provide(KEY, sequenceOf)
}

export function useCandidatureNavigation(candidatureUuid: MaybeRefOrGetter<string>) {
  const { openCandidature } = useCandidaturePanelRoutes()
  const sequenceOf = inject(KEY, null)
  if (!sequenceOf) {
    throw new Error('useCandidatureNavigation must be used within provideCandidatureSequence')
  }

  const position = computed(() => findCandidaturePosition(sequenceOf(toValue(candidatureUuid)), toValue(candidatureUuid)))

  function navigateTo(uuid: string): void {
    openCandidature({ candidatureUuid: uuid })
  }

  function goPrevious(): void {
    if (position.value?.previousUuid) {
      navigateTo(position.value.previousUuid)
    }
  }

  function goNext(): void {
    if (position.value?.nextUuid) {
      navigateTo(position.value.nextUuid)
    }
  }

  return { position, navigateTo, goPrevious, goNext }
}
