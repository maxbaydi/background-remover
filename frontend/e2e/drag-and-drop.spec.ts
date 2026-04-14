import path from "node:path"
import { fileURLToPath } from "node:url"
import { expect, test } from "@playwright/test"

const dir = path.dirname(fileURLToPath(import.meta.url))

test.describe("Drag and drop", () => {
  test("file chooser accepts png", async ({ page }) => {
    await page.goto("/")
    const filePath = path.join(dir, "fixtures", "test-photo.png")

    const [chooser] = await Promise.all([
      page.waitForEvent("filechooser"),
      page.getByText(/нажмите для выбора/i).click(),
    ])
    await chooser.setFiles(filePath)

    await expect(page.getByAltText("Оригинал")).toBeVisible()
  })
})
