import { AnimatePresence, motion } from "framer-motion"
import { Upload } from "lucide-react"
import { useCallback, useEffect } from "react"
import { useDropzone } from "react-dropzone"
import { Slider } from "@/components/ui/slider"
import { ACCEPTED_IMAGE_TYPES } from "@/lib/constants"
import { cn } from "@/lib/utils"
import { useImageComparison } from "@/hooks/use-image-comparison"
import { useImageZoom } from "@/hooks/use-image-zoom"

type ImagePreviewProps = {
  originalUrl: string
  resultUrl: string | null
  onReplace?: (file: File) => void
  disabled?: boolean
}

export function ImagePreview({
  originalUrl,
  resultUrl,
  onReplace,
  disabled,
}: ImagePreviewProps) {
  const {
    sliderPosition,
    setSliderPosition,
    containerRef,
    handleMove,
    handlePointerDown,
    handlePointerUp,
  } = useImageComparison()

  const {
    zoom,
    isZoomed,
    isPanActive,
    imageStyle,
    startPan,
    movePan,
    endPan,
    resetZoom,
  } = useImageZoom(containerRef)

  useEffect(() => {
    resetZoom()
  }, [originalUrl, resetZoom])

  useEffect(() => {
    const onMove = (e: PointerEvent) => {
      movePan(e.clientX, e.clientY)
      handleMove(e.clientX)
    }
    const onUp = () => {
      endPan()
      handlePointerUp()
    }
    window.addEventListener("pointermove", onMove)
    window.addEventListener("pointerup", onUp)
    return () => {
      window.removeEventListener("pointermove", onMove)
      window.removeEventListener("pointerup", onUp)
    }
  }, [handleMove, handlePointerUp, movePan, endPan])

  const onContainerPointerDown = useCallback(
    (e: React.PointerEvent) => {
      if ((e.target as HTMLElement).closest('[role="separator"]')) {
        e.preventDefault()
        handlePointerDown()
        return
      }
      if (startPan(e.clientX, e.clientY)) {
        e.preventDefault()
      }
    },
    [handlePointerDown, startPan]
  )

  const onDrop = useCallback(
    (accepted: File[]) => {
      if (accepted[0] && onReplace) onReplace(accepted[0])
    },
    [onReplace]
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_IMAGE_TYPES,
    multiple: false,
    noClick: true,
    noKeyboard: true,
    disabled: disabled || !onReplace,
  })

  return (
    <div {...getRootProps()} className="relative space-y-4">
      <input {...getInputProps()} />
      <div
        ref={containerRef}
        className={cn(
          "relative mx-auto aspect-video max-h-[min(70vh,560px)] w-full overflow-hidden rounded-xl border border-border bg-muted/30",
          isZoomed && !isPanActive && "cursor-grab",
          isPanActive && "cursor-grabbing"
        )}
        onPointerDown={onContainerPointerDown}
        onDoubleClick={resetZoom}
      >
        <img
          src={originalUrl}
          alt="Оригинал"
          className="absolute inset-0 size-full object-contain"
          style={imageStyle}
          draggable={false}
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
                style={imageStyle}
                draggable={false}
              />
            </div>
            <div
              className="absolute inset-y-0 z-10 w-1 cursor-ew-resize bg-primary shadow-md"
              style={{
                left: `${sliderPosition}%`,
                transform: "translateX(-50%)",
              }}
              role="separator"
              aria-orientation="vertical"
              aria-valuenow={Math.round(sliderPosition)}
              aria-valuemin={0}
              aria-valuemax={100}
            />
          </>
        ) : null}

        <AnimatePresence>
          {isDragActive ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
              className="absolute inset-0 z-20 flex flex-col items-center justify-center gap-2 bg-primary/10 backdrop-blur-[2px]"
            >
              <Upload className="size-10 text-primary" />
              <span className="text-sm font-medium text-primary">
                Заменить изображение
              </span>
            </motion.div>
          ) : null}
        </AnimatePresence>

        <AnimatePresence>
          {isZoomed ? (
            <motion.span
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute right-2 top-2 z-10 rounded-md bg-background/70 px-2 py-0.5 text-xs font-medium text-foreground backdrop-blur-sm"
            >
              {zoom.scale.toFixed(1)}×
            </motion.span>
          ) : null}
        </AnimatePresence>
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
