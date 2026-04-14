export interface ModelInfo {
  id: string
  name: string
}

export interface ModelsResponse {
  models: ModelInfo[]
  default_model: string
}

export interface ProcessingState {
  status: "idle" | "uploading" | "processing" | "done" | "error"
  progress: number
  error: string | null
}

export interface ImageFile {
  file: File
  preview: string
  width: number
  height: number
}

export interface ProcessedResult {
  blob: Blob
  url: string
  format: OutputFormat
}

export type OutputFormat = "png" | "webp"

export interface ProcessingStep {
  step: string
  message: string
}

declare global {
  interface Window {
    pywebview?: {
      api?: {
        save_file: (base64Data: string, filename: string) => Promise<boolean>
      }
    }
  }
}
