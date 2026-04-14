import { render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"

const {
  mockProcessImage,
  mockSetOutputFormat,
  mockDownloadResult,
  mockReset,
} = vi.hoisted(() => ({
  mockProcessImage: vi.fn(),
  mockSetOutputFormat: vi.fn(),
  mockDownloadResult: vi.fn(),
  mockReset: vi.fn(),
}))

vi.mock("@/hooks/use-file-upload", () => ({
  useFileUpload: () => ({
    imageFile: {
      file: new File(["img"], "test.png", { type: "image/png" }),
      preview: "blob:preview",
      width: 100,
      height: 100,
    },
    error: null,
    handleFile: vi.fn(),
    reset: vi.fn(),
    clearError: vi.fn(),
  }),
}))

vi.mock("@/hooks/use-background-removal", () => ({
  useBackgroundRemoval: () => ({
    state: { status: "done", progress: 100, error: null },
    result: {
      blob: new Blob(["png"], { type: "image/png" }),
      url: "blob:result",
      format: "png",
    },
    models: [{ id: "birefnet-general", name: "BiRefNet General" }],
    selectedModel: "birefnet-general",
    outputFormat: "png",
    setSelectedModel: vi.fn(),
    setOutputFormat: mockSetOutputFormat,
    processImage: mockProcessImage,
    reset: mockReset,
    downloadResult: mockDownloadResult,
  }),
}))

import App from "@/App"

describe("App download format controls", () => {
  it("changes download format without restarting background removal", async () => {
    render(<App />)

    await userEvent.click(screen.getByRole("button", { name: "WebP" }))

    expect(mockSetOutputFormat).toHaveBeenCalledWith("webp")
    expect(mockProcessImage).not.toHaveBeenCalled()
  })
})
