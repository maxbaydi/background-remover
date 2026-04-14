import { motion } from "framer-motion"
import { useEffect } from "react"
import { Slider } from "@/components/ui/slider"
import { cn } from "@/lib/utils"
import { useImageComparison } from "@/hooks/use-image-comparison"

type ImagePreviewProps = {
  originalUrl: string
  resultUrl: string | null
}

export function ImagePreview({ originalUrl, resultUrl }: ImagePreviewProps) {
  const {
    sliderPosition,
    setSliderPosition,
    containerRef,
    handleMove,
    handlePointerDown,
    handlePointerUp,
  } = useImageComparison()

  useEffect(() => {
    const onMove = (e: PointerEvent) => handleMove(e.clientX)
    const onUp = () => handlePointerUp()
    window.addEventListener("pointermove", onMove)
    window.addEventListener("pointerup", onUp)
    return () => {
      window.removeEventListener("pointermove", onMove)
      window.removeEventListener("pointerup", onUp)
    }
  }, [handleMove, handlePointerUp])

  return (
    <div className="space-y-4">
      <div
        ref={containerRef}
        className={cn(
          "relative mx-auto aspect-video max-h-[min(70vh,560px)] w-full overflow-hidden rounded-xl border border-border bg-muted/30"
        )}
      >
        <img
          src={originalUrl}
          alt="Оригинал"
          className="absolute inset-0 size-full object-contain"
        />
        {resultUrl ? (
          <>
            <div
              className="checkerboard absolute inset-0"
              style={{
                clipPath: `inset(0 ${100 - sliderPosition}% 0 0)`,
              }}
            >
              <motion.img
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                src={resultUrl}
                alt="Результат"
                className="absolute inset-0 size-full object-contain"
              />
            </div>
            <div
              className="absolute inset-y-0 z-10 w-1 cursor-ew-resize bg-primary shadow-md"
              style={{ left: `${sliderPosition}%`, transform: "translateX(-50%)" }}
              onPointerDown={(e) => {
                e.preventDefault()
                handlePointerDown()
              }}
              role="separator"
              aria-orientation="vertical"
              aria-valuenow={Math.round(sliderPosition)}
              aria-valuemin={0}
              aria-valuemax={100}
            />
          </>
        ) : null}
      </div>
      {resultUrl ? (
        <div className="px-2">
          <Slider
            value={[sliderPosition]}
            onValueChange={(v) => {
              const next = Array.isArray(v) ? v[0] : v
              setSliderPosition(
                typeof next === "number" ? next : sliderPosition
              )
            }}
            min={0}
            max={100}
            step={0.5}
            aria-label="Сравнение до и после"
          />
        </div>
      ) : null}
    </div>
  )
}
