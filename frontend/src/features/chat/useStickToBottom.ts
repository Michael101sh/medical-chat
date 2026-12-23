import { useCallback, useLayoutEffect, useRef } from 'react'

const NEAR_PX = 80

/** Follows new content, unless the reader has scrolled up. */
export function useStickToBottom(content: unknown) {
  const ref = useRef<HTMLDivElement>(null)
  const following = useRef(true)

  useLayoutEffect(() => {
    const box = ref.current
    if (box && following.current) box.scrollTop = box.scrollHeight
  }, [content])

  function onScroll() {
    const box = ref.current
    if (box) following.current = box.scrollHeight - box.scrollTop - box.clientHeight < NEAR_PX
  }

  /** Call when the reader asks a new question. */
  const follow = useCallback(() => {
    following.current = true
  }, [])

  return { ref, onScroll, follow }
}
