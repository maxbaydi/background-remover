import { render, screen } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { describe, expect, it, vi } from "vitest"
import { DropZone } from "@/components/drop-zone"

describe("DropZone", () => {
  it("renders upload prompt", () => {
    render(<DropZone onFileAccepted={vi.fn()} />)
    expect(screen.getByText(/перетащите/i)).toBeInTheDocument()
  })

  it("shows disabled state", () => {
    render(<DropZone onFileAccepted={vi.fn()} disabled />)
    const zone = screen.getByRole("presentation")
    expect(zone).toHaveClass("opacity-50")
  })

  it("calls onFileAccepted with valid file", async () => {
    const onFile = vi.fn()
    const user = userEvent.setup()
    render(<DropZone onFileAccepted={onFile} />)

    const input = screen.getByTestId("file-input")
    const file = new File(["test"], "test.png", { type: "image/png" })

    await user.upload(input, file)
    expect(onFile).toHaveBeenCalledWith(file)
  })
})
