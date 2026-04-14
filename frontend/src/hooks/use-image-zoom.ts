import { useCallback, useEffect, useRef, useState } from "react"

interface ZoomState {
  scale: number
  x: number
  y: number
}

const INITIAL: ZoomState = { scale: 1, x: 0, y: 0 }
const MIN_SCALE = 1
const MAX_SCALE = 5
const ZOOM_FACTOR = 1.15
const SNAP_THRESHOLD = 0.03

export function useImageZoom(
  containerRef: React.RefObject<HTMLDivElement | null>
) {
  const [zoom, setZoom] = useState<ZoomState>(INITIAL)
  const [isPanActive, setIsPanActive] = useState(false)
  const latestZoom = useRef(zoom)
  latestZoom.current = zoom

  const panOrigin = useRef({ mx: 0, my: 0, tx: 0, ty: 0, scale: 1 })
  const panActive = useRef(false)

  const handleWheel = useCallback(
    (e: WheelEvent) => {
      e.preventDefault()
      const el = containerRef.current
      if (!el) return

      const rect = el.getBoundingClientRect()
      const mx = e.clientX - rect.left
      const my = e.clientY - rect.top
      const cx = rect.width / 2
      const cy = rect.height / 2

      setZoom((prev) => {
        const dir = e.deltaY < 0 ? ZOOM_FACTOR : 1 / ZOOM_FACTOR
        const next = Math.min(Math.max(prev.scale * dir, MIN_SCALE), MAX_SCALE)
        if (next <= MIN_SCALE + SNAP_THRESHOLD) return INITIAL
        const d = 1 / next - 1 / prev.scale
        return {
          scale: next,
          x: prev.x + (mx - cx) * d,
          y: prev.y + (my - cy) * d,
        }
      })
    },
    [containerRef]
  )

  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    el.addEventListener("wheel", handleWheel, { passive: false })
    return () => el.removeEventListener("wheel", handleWheel)
  }, [containerRef, handleWheel])

  const startPan = useCallback((clientX: number, clientY: number): boolean => {
    const cur = latestZoom.current
    if (cur.scale <= MIN_SCALE) return false
    panActive.current = true
    setIsPanActive(true)
    panOrigin.current = {
      mx: clientX,
      my: clientY,
      tx: cur.x,
      ty: cur.y,
      scale: cur.scale,
    }
    return true
  }, [])

  const movePan = useCallback((clientX: number, clientY: number) => {
    if (!panActive.current) return
    const p = panOrigin.current
    setZoom((prev) => ({
      ...prev,
      x: p.tx + (clientX - p.mx) / p.scale,
      y: p.ty + (clientY - p.my) / p.scale,
    }))
  }, [])

  const endPan = useCallback(() => {
    if (!panActive.current) return
    panActive.current = false
    setIsPanActive(false)
  }, [])

  const resetZoom = useCallback(() => setZoom(INITIAL), [])

  const isZoomed = zoom.scale > MIN_SCALE

  const imageStyle: React.CSSProperties | undefined = isZoomed
    ? {
        transformOrigin: "center",
        transform: `translate(${zoom.x}px, ${zoom.y}px) scale(${zoom.scale})`,
      }
    : undefined

  return {
    zoom,
    isZoomed,
    isPanActive,
    imageStyle,
    startPan,
    movePan,
    endPan,
    resetZoom,
  }
}
