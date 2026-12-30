import { useEffect, useState } from 'react'

export function useIsSlow(isWaiting: boolean, afterMs: number): boolean {
  const [isSlow, setIsSlow] = useState(false)
  useEffect(() => {
    if (!isWaiting) return
    const timer = window.setTimeout(() => {
      setIsSlow(true)
    }, afterMs)
    return () => {
      window.clearTimeout(timer)
      setIsSlow(false)
    }
  }, [isWaiting, afterMs])
  return isSlow
}
