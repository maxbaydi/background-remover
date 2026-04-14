import { useCallback, useEffect, useState } from "react"
import { apiClient } from "@/services/api-client"
import type {
  ModelInfo,
  OutputFormat,
  ProcessedResult,
  ProcessingState,
} from "@/types"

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

  useEffect(() => {
    apiClient
      .fetchModels()
      .then((data) => {
        setModels(data.models)
        setSelectedModel(data.default_model)
      })
      .catch(() => {})
  }, [])

  const processImage = useCallback(
    async (file: File) => {
      setState({ status: "processing", progress: 0, error: null })
      setResult((prev) => {
        if (prev?.url) {
          URL.revokeObjectURL(prev.url)
        }
        return null
      })

      try {
        const blob = await apiClient.removeBackground(
          file,
          selectedModel,
          outputFormat
        )
        const url = URL.createObjectURL(blob)
        setResult({ blob, url, format: outputFormat })
        setState({ status: "done", progress: 100, error: null })
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Неизвестная ошибка"
        setState({ status: "error", progress: 0, error: message })
      }
    },
    [selectedModel, outputFormat]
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

  const downloadResult = useCallback(() => {
    setResult((current) => {
      if (!current) return current
      const a = document.createElement("a")
      a.href = current.url
      a.download = `background-removed.${current.format}`
      a.click()
      return current
    })
  }, [])

  return {
    state,
    result,
    models,
    selectedModel,
    outputFormat,
    setSelectedModel,
    setOutputFormat,
    processImage,
    reset,
    downloadResult,
  }
}
