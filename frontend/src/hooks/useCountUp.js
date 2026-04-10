// ============================================================
// src/hooks/useCountUp.js
// Animates a number from 0 to target — used for KPI metrics
// ============================================================
import { useState, useEffect, useRef } from 'react'

export function useCountUp(target, duration = 1200, startOnMount = true) {
  const [value, setValue] = useState(0)
  const frameRef = useRef(null)
  const startTimeRef = useRef(null)

  useEffect(() => {
    if (!startOnMount || target === null || target === undefined) return
    const numTarget = Number(target)
    if (isNaN(numTarget)) return

    const animate = (timestamp) => {
      if (!startTimeRef.current) startTimeRef.current = timestamp
      const elapsed = timestamp - startTimeRef.current
      const progress = Math.min(elapsed / duration, 1)
      // Ease-out cubic
      const ease = 1 - Math.pow(1 - progress, 3)
      setValue(Math.floor(ease * numTarget))
      if (progress < 1) {
        frameRef.current = requestAnimationFrame(animate)
      } else {
        setValue(numTarget)
      }
    }

    frameRef.current = requestAnimationFrame(animate)
    return () => {
      if (frameRef.current) cancelAnimationFrame(frameRef.current)
      startTimeRef.current = null
    }
  }, [target, duration, startOnMount])

  return value
}

export default useCountUp
