import type { MaybeRefOrGetter, WritableComputedRef } from 'vue'
import { computed, toValue } from 'vue'
import { useRoute, useRouter } from 'vue-router'

declare module 'vue-router' {
  interface RouteMeta {
    tab?: string
  }
}

export function useRouteTab<T extends string>(
  routeNames: MaybeRefOrGetter<Record<T, string>>,
  fallback: T,
): WritableComputedRef<T> {
  const route = useRoute()
  const router = useRouter()

  function isTab(value: unknown): value is T {
    return typeof value === 'string' && Object.hasOwn(toValue(routeNames), value)
  }

  return computed<T>({
    // route.meta merges nested routes, where a panel can have a tab of the same name
    get: () => route.matched.map(({ meta }) => meta.tab).find(isTab) ?? fallback,
    set: (tab) => {
      void router.push({ name: toValue(routeNames)[tab] })
    },
  })
}
