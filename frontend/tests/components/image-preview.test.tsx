import { render, screen } from "@testing-library/react"
import { describe, expect, it } from "vitest"
import { ImagePreview } from "@/components/image-preview"

describe("ImagePreview", () => {
  it("shows original image", () => {
    render(
      <ImagePreview originalUrl="data:image/png;base64,test" resultUrl={null} />
    )
    const img = screen.getByAltText("Оригинал")
    expect(img).toBeInTheDocument()
  })

  it("shows both images when result available", () => {
    render(
      <ImagePreview
        originalUrl="data:image/png;base64,orig"
        resultUrl="data:image/png;base64,result"
      />
    )
    expect(screen.getByAltText("Оригинал")).toBeInTheDocument()
    expect(screen.getByAltText("Результат")).toBeInTheDocument()
  })

  it("shows comparison slider when result exists", () => {
    render(
      <ImagePreview
        originalUrl="data:image/png;base64,orig"
        resultUrl="data:image/png;base64,result"
      />
    )
    expect(
      screen.getByRole("group", { name: /сравнение до и после/i })
    ).toBeInTheDocument()
  })
})
