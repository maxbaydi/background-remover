import { render, screen } from "@testing-library/react"
import { describe, expect, it, vi } from "vitest"
import { ModelSelector } from "@/components/model-selector"

const mockModels = [
  { id: "birefnet-general", name: "BiRefNet General" },
  { id: "u2net", name: "U2-Net" },
]

describe("ModelSelector", () => {
  it("renders with models", () => {
    render(
      <ModelSelector
        models={mockModels}
        selected="birefnet-general"
        onSelect={vi.fn()}
        disabled={false}
      />
    )
    expect(
      screen.getByRole("combobox", { name: /модель сегментации/i })
    ).toBeInTheDocument()
  })

  it("shows disabled state", () => {
    render(
      <ModelSelector
        models={mockModels}
        selected="birefnet-general"
        onSelect={vi.fn()}
        disabled
      />
    )
    expect(
      screen.getByRole("combobox", { name: /модель сегментации/i })
    ).toBeDisabled()
  })
})
