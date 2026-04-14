import { render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"

const { mockClearError, mockRemovalReset } = vi.hoisted(() => ({
  mockClearError: vi.fn(),
  mockRemovalReset: vi.fn(),
}))

vi.mock("@/hooks/use-file-upload", () => ({
  useFileUpload: () => ({
    imageFile: null,
    error: "Файл слишком большой",
    handleFile: vi.fn(),
    reset: vi.fn(),
    clearError: mockClearError,
  }),
}))

vi.mock("@/hooks/use-background-removal", () => ({
  useBackgroundRemoval: () => ({
    state: { status: "idle", progress: 0, error: null },
    result: null,
    models: [],
    selectedModel: "birefnet-general",
    outputFormat: "png",
    setSelectedModel: vi.fn(),
    setOutputFormat: vi.fn(),
    processImage: vi.fn(),
    reset: mockRemovalReset,
    downloadResult: vi.fn(),
  }),
}))

import App from "@/App"

describe("App", () => {
  it("shows upload error even when no image preview exists", () => {
    render(<App />)

    expect(screen.getByRole("alert")).toHaveTextContent("Файл слишком большой")
  })

  it("dismisses upload error without touching removal state", async () => {
    render(<App />)

    await userEvent.click(screen.getByRole("button", { name: /закрыть/i }))

    expect(mockClearError).toHaveBeenCalledTimes(1)
    expect(mockRemovalReset).not.toHaveBeenCalled()
  })
})
