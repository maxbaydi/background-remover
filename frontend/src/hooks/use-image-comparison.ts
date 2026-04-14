import { useCallback, useRef, useState } from "react"

export function useImageComparison() {
  const [sliderPosition, setSliderPosition] = useState(50)
  const containerRef = useRef<HTMLDivElement>(null)
  const isDragging = useRef(false)

  const handleMove = useCallback((clientX: number) => {
    if (!containerRef.current || !isDragging.current) return
    const rect = containerRef.current.getBoundingClientRect()
    const x = clientX - rect.left
    const percentage = Math.max(0, Math.min(100, (x / rect.width) * 100))
    setSliderPosition(percentage)
  }, [])

  const handlePointerDown = useCallback(() => {
    isDragging.current = true
  }, [])

  const handlePointerUp = useCallback(() => {
    isDragging.current = false
  }, [])

  return {
    sliderPosition,
    setSliderPosition,
    containerRef,
    handleMove,
    handlePointerDown,
    handlePointerUp,
  }
}
