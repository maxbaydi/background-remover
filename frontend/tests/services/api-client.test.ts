import { beforeEach, describe, expect, it, vi } from "vitest"
import { apiClient } from "@/services/api-client"

describe("apiClient", () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it("fetchModels returns models list", async () => {
    const mockResponse = {
      models: [{ id: "birefnet-general", name: "BiRefNet General" }],
      default_model: "birefnet-general",
    }

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: () => Promise.resolve(mockResponse),
    })

    const result = await apiClient.fetchModels()
    expect(result.models).toHaveLength(1)
    expect(result.default_model).toBe("birefnet-general")
  })

  it("removeBackground sends file and returns blob", async () => {
    const mockBlob = new Blob(["fake-image"], { type: "image/png" })

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      blob: () => Promise.resolve(mockBlob),
    })

    const file = new File(["test"], "test.png", { type: "image/png" })
    const result = await apiClient.removeBackground(
      file,
      "birefnet-general",
      "png"
    )
    expect(result).toBeInstanceOf(Blob)
  })

  it("removeBackground throws on error response", async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 400,
      json: () => Promise.resolve({ error: "Invalid file" }),
    })

    const file = new File(["test"], "test.png", { type: "image/png" })
    await expect(
      apiClient.removeBackground(file, "birefnet-general", "png")
    ).rejects.toThrow()
  })
})
