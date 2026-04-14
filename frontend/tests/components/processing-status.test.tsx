import { render, screen } from "@testing-library/react"
import { describe, expect, it } from "vitest"
import { ProcessingStatus } from "@/components/processing-status"

describe("ProcessingStatus", () => {
  it("shows spinner when processing", () => {
    render(<ProcessingStatus status="processing" />)
    expect(screen.getByRole("status")).toBeInTheDocument()
  })

  it("shows nothing when idle", () => {
    const { container } = render(<ProcessingStatus status="idle" />)
    expect(container.firstChild).toBeNull()
  })
})
