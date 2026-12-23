import type { MaybeRefOrGetter } from 'vue'
import type { AgentRecherche, CreateAgentPayload } from '../types'
import { useMutation } from '@pinia/colada'
import { computed, ref, toValue } from 'vue'
import { useToast } from '@/composables/ui/useToast'
import { createAgent, searchAgentByEmail } from '../api'

export type AgentSearchStatus = 'idle' | 'found' | 'not-found'

interface FindOrCreateAgentOptions<TVariables, TResult> {
  action: (agent: AgentRecherche, variables: TVariables, organismeUuid: string) => Promise<TResult>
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

  const createMutation = useMutation({
    mutation: (payload: CreateAgentPayload) => createAgent(payload),
  })

  async function resolve(organismeId: string): Promise<AgentRecherche> {
    if (status.value === 'not-found') {
      const agent = await createMutation.mutateAsync({
        email: searchedEmail.value,
        organisme_id: organismeId,
      })
      foundAgent.value = agent
      status.value = 'found'
      return agent
    }
    if (!foundAgent.value) {
      throw new Error('Aucun agent n\'a été recherché.')
    }
    return foundAgent.value
  }

  const actionMutation = useMutation({
    mutation: ({ agent, variables, organismeId }: { agent: AgentRecherche, variables: TVariables, organismeId: string }) =>
      options.action(agent, variables, organismeId),
    onSettled: (_data, _error, { organismeId }) => options.onSettled(organismeId),
  })

  async function run(variables: TVariables): Promise<TResult> {
    const organismeId = toValue(organismeUuid)
    const agent = await resolve(organismeId)
    return actionMutation.mutateAsync({ agent, variables, organismeId })
  }

  const submitting = computed(() => createMutation.isLoading.value || actionMutation.isLoading.value)

  return {
    status,
    foundAgent,
    searching,
    search,
    run,
    submitting,
    reset,
  }
}
