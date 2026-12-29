import type { MaybeRefOrGetter } from 'vue'
import type { AgentRecherche } from '../types'
import { useMutation } from '@pinia/colada'
import { ref, toValue } from 'vue'
import { useToast } from '@/composables/ui/useToast'
import { searchAgentByEmail } from '../api'

export type AgentSearchStatus = 'idle' | 'found' | 'not-found'

interface FindOrCreateAgentOptions<TVariables, TResult> {
  action: (email: string, variables: TVariables, organismeUuid: string) => Promise<TResult>
  onSettled: (organismeUuid: string) => unknown
}

export function useFindOrCreateAgent<TVariables, TResult>(
  organismeUuid: MaybeRefOrGetter<string>,
  options: FindOrCreateAgentOptions<TVariables, TResult>,
) {
  const { addToast } = useToast()

  const status = ref<AgentSearchStatus>('idle')
  const foundAgent = ref<AgentRecherche | null>(null)
  const searchedEmail = ref('')
  const searching = ref(false)

  function reset(): void {
    status.value = 'idle'
    foundAgent.value = null
    searchedEmail.value = ''
  }

  async function search(email: string): Promise<void> {
    reset()
    searching.value = true
    try {
      const agent = await searchAgentByEmail(toValue(organismeUuid), email)
      foundAgent.value = agent
      searchedEmail.value = email
      status.value = agent ? 'found' : 'not-found'
    }
    catch {
      addToast({ variant: 'error', title: 'La recherche a échoué' })
    }
    finally {
      searching.value = false
    }
  }

  const actionMutation = useMutation({
    mutation: ({ email, variables, organismeId }: { email: string, variables: TVariables, organismeId: string }) =>
      options.action(email, variables, organismeId),
    onSettled: (_data, _error, { organismeId }) => options.onSettled(organismeId),
  })

  async function run(variables: TVariables): Promise<TResult> {
    if (status.value === 'idle') {
      throw new Error('Aucun agent n\'a été recherché.')
    }
    return actionMutation.mutateAsync({
      email: searchedEmail.value,
      variables,
      organismeId: toValue(organismeUuid),
    })
  }

  return {
    status,
    foundAgent,
    searchedEmail,
    searching,
    search,
    run,
    submitting: actionMutation.isLoading,
    reset,
  }
}
