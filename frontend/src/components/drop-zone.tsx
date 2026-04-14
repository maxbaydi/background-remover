import { motion } from "framer-motion"
import { Upload } from "lucide-react"
import { useCallback, useEffect } from "react"
import { useDropzone } from "react-dropzone"
import { cn } from "@/lib/utils"
import { ACCEPTED_IMAGE_TYPES } from "@/lib/constants"

type DropZoneProps = {
  onFileAccepted: (file: File) => void
  disabled?: boolean
}

export function DropZone({ onFileAccepted, disabled }: DropZoneProps) {
  const onDrop = useCallback(
    (accepted: File[]) => {
      const file = accepted[0]
      if (file) onFileAccepted(file)
    },
    [onFileAccepted]
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_IMAGE_TYPES,
    multiple: false,
    disabled,
    noClick: disabled,
    noKeyboard: disabled,
  })

  useEffect(() => {
    const onPaste = (e: ClipboardEvent) => {
      if (disabled) return
      const item = e.clipboardData?.files?.[0]
      if (item && item.type.startsWith("image/")) {
        e.preventDefault()
        onFileAccepted(item)
      }
    }
    window.addEventListener("paste", onPaste)
    return () => window.removeEventListener("paste", onPaste)
  }, [disabled, onFileAccepted])

  return (
    <motion.div
      className={cn(
        "rounded-xl border-2 border-dashed border-muted-foreground/30 bg-card/50 p-10 text-center transition-colors",
        isDragActive && "border-primary bg-primary/5",
        disabled && "pointer-events-none"
      )}
      whileHover={disabled ? undefined : { scale: 1.01 }}
      transition={{ type: "spring", stiffness: 400, damping: 25 }}
    >
      <div
        {...getRootProps({
          className: cn(
            "cursor-pointer focus:outline-none focus-visible:ring-2 focus-visible:ring-ring",
            disabled && "opacity-50"
          ),
        })}
      >
        <input {...getInputProps()} data-testid="file-input" />
        <Upload className="mx-auto mb-4 size-12 text-muted-foreground" />
        <p className="text-lg font-medium text-foreground">
          Перетащите изображение сюда или нажмите для выбора
        </p>
        <p className="mt-2 text-sm text-muted-foreground">
          PNG, JPEG, WebP, BMP, TIFF · до 20 МБ
        </p>
      </div>
    </motion.div>
  )
}
