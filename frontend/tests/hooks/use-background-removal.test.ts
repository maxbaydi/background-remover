import { act, renderHook } from "@testing-library/react"
import { beforeEach, describe, expect, it, vi } from "vitest"

const { mockRemove, mockFetchModels } = vi.hoisted(() => ({
  mockRemove: vi.fn(),
  mockFetchModels: vi.fn().mockResolvedValue({
    models: [{ id: "birefnet-general", name: "BiRefNet General" }],
    default_model: "birefnet-general",
  }),
}))

vi.mock("@/services/api-client", () => ({
  apiClient: {
    removeBackground: mockRemove,
    fetchModels: mockFetchModels,
  },
}))

class MockEventSource {
  onmessage: ((event: MessageEvent) => void) | null = null
  onerror: ((event: Event) => void) | null = null
  close = vi.fn()
}
vi.stubGlobal("EventSource", MockEventSource)

import { useBackgroundRemoval } from "@/hooks/use-background-removal"

describe("useBackgroundRemoval", () => {
  beforeEach(() => {
    mockRemove.mockReset()
    mockFetchModels.mockResolvedValue({
      models: [{ id: "birefnet-general", name: "BiRefNet General" }],
      default_model: "birefnet-general",
    })
    vi.restoreAllMocks()
  })

  it("starts in idle state", () => {
    const { result } = renderHook(() => useBackgroundRemoval())
    expect(result.current.state.status).toBe("idle")
    expect(result.current.result).toBeNull()
  })

  it("sets error on processing failure", async () => {
    mockRemove.mockRejectedValue(new Error("Server error"))

    const { result } = renderHook(() => useBackgroundRemoval())
    const file = new File(["test"], "test.png", { type: "image/png" })

    await act(async () => {
      await result.current.processImage(file)
    })

    expect(result.current.state.status).toBe("error")
    expect(result.current.state.error).toBeTruthy()
  })

  it("clears result on reset", async () => {
    const { result } = renderHook(() => useBackgroundRemoval())

    act(() => {
      result.current.reset()
    })

    expect(result.current.state.status).toBe("idle")
    expect(result.current.result).toBeNull()
  })

  it("uses a fixed processing format regardless of download format", async () => {
    mockRemove.mockResolvedValue(new Blob(["png"], { type: "image/png" }))

    const { result } = renderHook(() => useBackgroundRemoval())
    const file = new File(["test"], "test.png", { type: "image/png" })

    act(() => {
      result.current.setOutputFormat("webp")
    })

    await act(async () => {
      await result.current.processImage(file)
    })

    expect(mockRemove).toHaveBeenCalledWith(
      file,
      "birefnet-general",
      "png"
    )
  })

  it("downloads the processed result through a real anchor element", async () => {
    mockRemove.mockResolvedValue(new Blob(["png"], { type: "image/png" }))
    const clickSpy = vi
      .spyOn(HTMLAnchorElement.prototype, "click")
      .mockImplementation(() => {})
    const appendSpy = vi.spyOn(document.body, "appendChild")
    const objectUrlSpy = vi
      .spyOn(URL, "createObjectURL")
      .mockReturnValue("blob:test")
    vi.spyOn(URL, "revokeObjectURL").mockImplementation(() => {})

    const { result } = renderHook(() => useBackgroundRemoval())
    const file = new File(["test"], "test.png", { type: "image/png" })

    await act(async () => {
      await result.current.processImage(file)
    })

    await act(async () => {
      await result.current.downloadResult()
    })

    expect(appendSpy).toHaveBeenCalled()
    expect(clickSpy).toHaveBeenCalled()
    expect(objectUrlSpy).toHaveBeenCalled()
  })
})
