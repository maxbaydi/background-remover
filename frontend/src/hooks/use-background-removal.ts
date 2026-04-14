import { useCallback, useEffect, useRef, useState } from "react"
import { API_BASE_URL } from "@/lib/constants"
import { apiClient } from "@/services/api-client"
import type {
  ModelInfo,
  OutputFormat,
  ProcessedResult,
  ProcessingState,
  ProcessingStep,
} from "@/types"

const PROCESSING_FORMAT: OutputFormat = "png"
const WEBP_QUALITY = 0.95

function loadImage(url: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const image = new Image()
    image.onload = () => resolve(image)
    image.onerror = () =>
      reject(new Error("Не удалось подготовить изображение для сохранения"))
    image.src = url
  })
}

async function convertBlobForDownload(
  blob: Blob,
  format: OutputFormat
): Promise<Blob> {
  if (format === "png" && blob.type === "image/png") {
    return blob
  }

  const sourceUrl = URL.createObjectURL(blob)

  try {
    const image = await loadImage(sourceUrl)
    const canvas = document.createElement("canvas")
    canvas.width = image.naturalWidth || image.width
    canvas.height = image.naturalHeight || image.height

    const context = canvas.getContext("2d")
    if (!context) {
      throw new Error("Не удалось подготовить изображение для сохранения")
    }

    context.clearRect(0, 0, canvas.width, canvas.height)
    context.drawImage(image, 0, 0)

    const mimeType = format === "webp" ? "image/webp" : "image/png"
    const quality = format === "webp" ? WEBP_QUALITY : undefined
    const convertedBlob = await new Promise<Blob>((resolve, reject) => {
      canvas.toBlob((value) => {
        if (value) {
          resolve(value)
          return
        }
        reject(new Error("Не удалось подготовить файл для сохранения"))
      }, mimeType, quality)
    })

    return convertedBlob
  } finally {
    URL.revokeObjectURL(sourceUrl)
  }
}

function blobToBase64(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onloadend = () => {
      const dataUrl = reader.result as string
      resolve(dataUrl.split(",")[1])
    }
    reader.onerror = reject
    reader.readAsDataURL(blob)
  })
}

async function triggerDownload(
  blob: Blob,
  format: OutputFormat
): Promise<void> {
  const filename = `background-removed.${format}`

  if (window.pywebview?.api?.save_file) {
    const base64Data = await blobToBase64(blob)
    await window.pywebview.api.save_file(base64Data, filename)
    return
  }

  const downloadUrl = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = downloadUrl
  link.download = filename
  link.rel = "noopener"
  link.style.display = "none"
  document.body.appendChild(link)
  link.click()
  window.setTimeout(() => {
    link.remove()
    URL.revokeObjectURL(downloadUrl)
  }, 100)
}

const SSE_URL = `${API_BASE_URL}/processing-status/stream`

export function useBackgroundRemoval() {
  const [state, setState] = useState<ProcessingState>({
    status: "idle",
    progress: 0,
    error: null,
  })
  const [result, setResult] = useState<ProcessedResult | null>(null)
  const [models, setModels] = useState<ModelInfo[]>([])
  const [selectedModel, setSelectedModel] = useState("birefnet-general")
  const [outputFormat, setOutputFormat] = useState<OutputFormat>("png")
  const [processingStep, setProcessingStep] = useState<ProcessingStep | null>(
    null
  )
  const eventSourceRef = useRef<EventSource | null>(null)

  useEffect(() => {
    apiClient
      .fetchModels()
      .then((data) => {
        setModels(data.models)
        setSelectedModel(data.default_model)
      })
      .catch(() => {})
  }, [])

  useEffect(() => {
    return () => {
      eventSourceRef.current?.close()
    }
  }, [])

  const processImage = useCallback(
    async (file: File) => {
      setState({ status: "processing", progress: 0, error: null })
      setProcessingStep(null)
      setResult((prev) => {
        if (prev?.url) {
          URL.revokeObjectURL(prev.url)
        }
        return null
      })

      const es = new EventSource(SSE_URL)
      eventSourceRef.current = es
      es.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data) as ProcessingStep
          setProcessingStep(data)
          if (data.step === "done") {
            es.close()
          }
        } catch {
          /* ignore malformed events */
        }
      }
      es.onerror = () => {
        es.close()
      }

      try {
        const blob = await apiClient.removeBackground(
          file,
          selectedModel,
          PROCESSING_FORMAT
        )
        const url = URL.createObjectURL(blob)
        setResult({ blob, url, format: PROCESSING_FORMAT })
        setState({ status: "done", progress: 100, error: null })
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Неизвестная ошибка"
        setState({ status: "error", progress: 0, error: message })
      } finally {
        es.close()
        eventSourceRef.current = null
        setProcessingStep(null)
      }
    },
    [selectedModel]
  )

  const reset = useCallback(() => {
    setResult((prev) => {
      if (prev?.url) {
        URL.revokeObjectURL(prev.url)
      }
      return null
    })
    setState({ status: "idle", progress: 0, error: null })
  }, [])

  const downloadResult = useCallback(async () => {
    if (!result) return

    try {
      const downloadBlob = await convertBlobForDownload(result.blob, outputFormat)
      await triggerDownload(downloadBlob, outputFormat)
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Не удалось сохранить результат"
      setState({ status: "error", progress: 0, error: message })
    }
  }, [outputFormat, result])

  return {
    state,
    result,
    models,
    selectedModel,
    outputFormat,
    processingStep,
    setSelectedModel,
    setOutputFormat,
    processImage,
    reset,
    downloadResult,
  }
}
