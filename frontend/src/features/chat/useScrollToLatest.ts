import { useLayoutEffect, useRef } from 'react'

/**
 * Puts the newest question at the top, when a chat opens or a question is added.
 * It does not follow the answer as it grows: that would push the bottom line out of sight.
 */
export function useScrollToLatest(count: number) {
  const ref = useRef<HTMLElement>(null)

  useLayoutEffect(() => {
    ref.current?.scrollIntoView?.({ block: 'start' })
  }, [count])

  return ref
}
