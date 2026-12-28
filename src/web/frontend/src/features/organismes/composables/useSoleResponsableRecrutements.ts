import type { MaybeRefOrGetter } from 'vue'
import type { AgentOrganisme } from '../types'
import { useQuery } from '@pinia/colada'
import { computed, toValue } from 'vue'
import { soleResponsableRecrutementsQuery } from '../queries'

export function useSoleResponsableRecrutements(organismeUuid: string, agent: MaybeRefOrGetter<AgentOrganisme | null>) {
  const query = useQuery(() => ({
    ...soleResponsableRecrutementsQuery({ organismeUuid, agentUuid: toValue(agent)?.uuid ?? '' }),
    enabled: toValue(agent) !== null,
  }))

  return {
    recrutements: computed(() => query.data.value ?? []),
    checking: query.isLoading,
    error: computed(() => query.error.value),
  }
}
