import { onTestFinished } from 'vitest'
import { effectScope } from 'vue'

export function withScope<T>(fn: () => T): T {
  const scope = effectScope()
  onTestFinished(() => scope.stop())
  return scope.run(fn) as T
}
