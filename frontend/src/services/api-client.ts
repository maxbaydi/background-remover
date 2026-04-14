import { API_BASE_URL } from "@/lib/constants"
import type { ModelsResponse, OutputFormat } from "@/types"

class ApiClient {
  constructor(private readonly baseUrl: string = API_BASE_URL) {}

  async fetchModels(): Promise<ModelsResponse> {
    const response = await fetch(`${this.baseUrl}/models`)
    if (!response.ok) {
      throw new Error(`Ошибка загрузки моделей: ${response.status}`)
    }
    return response.json() as Promise<ModelsResponse>
  }

  async removeBackground(
    file: File,
    model: string,
    outputFormat: OutputFormat
  ): Promise<Blob> {
    const formData = new FormData()
    formData.append("file", file)
    formData.append("model", model)
    formData.append("output_format", outputFormat)

    const response = await fetch(`${this.baseUrl}/remove-background`, {
      method: "POST",
      body: formData,
    })

    if (!response.ok) {
      const error = await response
        .json()
        .catch(() => ({ error: "Неизвестная ошибка" })) as {
        error?: string
        detail?: string
      }
      throw new Error(
        error.error || error.detail || `Ошибка: ${response.status}`
      )
    }

    return response.blob()
  }

  async checkHealth(): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseUrl}/health`)
      return response.ok
    } catch {
      return false
    }
  }
}

export const apiClient = new ApiClient()
