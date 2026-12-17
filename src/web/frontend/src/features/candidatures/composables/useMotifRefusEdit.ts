import type { MaybeRefOrGetter } from 'vue'
import type { MotifRefus } from '../types'
import type { CandidatureParams } from '@/api/params'
import { useMutation, useQueryCache } from '@pinia/colada'
import { toValue } from 'vue'
import { candidatureKeys, recrutementKeys } from '@/api/queryKeys'
import { useToast } from '@/composables/ui/useToast'
import { patchMotifRefus } from '../api'

export function useMotifRefusEdit(candidature: MaybeRefOrGetter<CandidatureParams>) {
  const queryCache = useQueryCache()
  const { addToast } = useToast()

  const mutation = useMutation({
    mutation: (motifRefus: MotifRefus) => patchMotifRefus(toValue(candidature), motifRefus),
    onSuccess: () => {
      addToast({ variant: 'success', title: 'Le motif de refus a été modifié' })
    },
    onError: () => {
      addToast({ variant: 'error', title: 'La modification du motif de refus a échoué' })
    },
    onSettled: () => {
      void queryCache.invalidateQueries({ key: candidatureKeys.root(toValue(candidature)) })
      void queryCache.invalidateQueries({ key: recrutementKeys.liste(toValue(candidature)) })
    },
  })

  return {
    edit: mutation.mutate,
    editing: mutation.isLoading,
  }
}
