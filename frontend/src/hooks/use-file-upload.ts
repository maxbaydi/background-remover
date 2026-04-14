import { useCallback, useState } from "react"
import {
  ACCEPTED_IMAGE_TYPES,
  MAX_FILE_SIZE_BYTES,
  MAX_FILE_SIZE_MB,
} from "@/lib/constants"
import { getImageDimensions } from "@/lib/utils"
import type { ImageFile } from "@/types"

const ACCEPTED_MIME_TYPES = new Set(Object.keys(ACCEPTED_IMAGE_TYPES))

export function useFileUpload() {
  const [imageFile, setImageFile] = useState<ImageFile | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleFile = useCallback(async (file: File) => {
    setError(null)

    if (!ACCEPTED_MIME_TYPES.has(file.type)) {
      setError(
        "Неподдерживаемый формат. Используйте PNG, JPEG, WebP, BMP или TIFF."
      )
      return
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
      setError(`Файл слишком большой. Максимум: ${MAX_FILE_SIZE_MB} МБ.`)
      return
    }

    try {
      const { width, height } = await getImageDimensions(file)
      const preview = URL.createObjectURL(file)
      setImageFile((prev) => {
        if (prev?.preview) URL.revokeObjectURL(prev.preview)
        return { file, preview, width, height }
      })
    } catch {
      setError("Не удалось прочитать изображение.")
    }
  }, [])

  const reset = useCallback(() => {
    setImageFile((prev) => {
      if (prev?.preview) {
        URL.revokeObjectURL(prev.preview)
      }
      return null
    })
    setError(null)
  }, [])

  const clearError = useCallback(() => {
    setError(null)
  }, [])

  return { imageFile, error, handleFile, reset, clearError }
}
