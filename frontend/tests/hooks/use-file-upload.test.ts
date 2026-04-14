import { act, renderHook } from "@testing-library/react"
import { describe, expect, it } from "vitest"
import { useFileUpload } from "@/hooks/use-file-upload"

describe("useFileUpload", () => {
  it("starts with null image", () => {
    const { result } = renderHook(() => useFileUpload())
    expect(result.current.imageFile).toBeNull()
  })

  it("validates file type", async () => {
    const { result } = renderHook(() => useFileUpload())
    const invalidFile = new File(["test"], "test.txt", { type: "text/plain" })

    await act(async () => {
      await result.current.handleFile(invalidFile)
    })

    expect(result.current.error).toBeTruthy()
    expect(result.current.imageFile).toBeNull()
  })

  it("validates file size", async () => {
    const { result } = renderHook(() => useFileUpload())
    const bigContent = new Uint8Array(25 * 1024 * 1024)
    const bigFile = new File([bigContent], "big.png", { type: "image/png" })

    await act(async () => {
      await result.current.handleFile(bigFile)
    })

    expect(result.current.error).toBeTruthy()
  })

  it("clears state on reset", async () => {
    const { result } = renderHook(() => useFileUpload())

    await act(async () => {
      result.current.reset()
    })

    expect(result.current.imageFile).toBeNull()
    expect(result.current.error).toBeNull()
  })

  it("clears upload error explicitly", async () => {
    const { result } = renderHook(() => useFileUpload())
    const invalidFile = new File(["test"], "test.txt", { type: "text/plain" })

    await act(async () => {
      await result.current.handleFile(invalidFile)
    })

    act(() => {
      result.current.clearError()
    })

    expect(result.current.error).toBeNull()
  })
})
