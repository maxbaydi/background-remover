import { render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { DownloadPanel } from "@/components/download-panel"

describe("DownloadPanel", () => {
  it("renders download button", () => {
    render(
      <DownloadPanel
        onDownload={vi.fn()}
        onReset={vi.fn()}
        format="png"
        onFormatChange={vi.fn()}
      />
    )
    expect(screen.getByText(/сохранить/i)).toBeInTheDocument()
  })

  it("calls onDownload on click", async () => {
    const onDownload = vi.fn()
    const user = userEvent.setup()
    render(
      <DownloadPanel
        onDownload={onDownload}
        onReset={vi.fn()}
        format="png"
        onFormatChange={vi.fn()}
      />
    )

    await user.click(screen.getByText(/сохранить/i))
    expect(onDownload).toHaveBeenCalled()
  })

  it("shows reset button", () => {
    render(
      <DownloadPanel
        onDownload={vi.fn()}
        onReset={vi.fn()}
        format="png"
        onFormatChange={vi.fn()}
      />
    )
    expect(screen.getByText(/новое/i)).toBeInTheDocument()
  })
})
