import path from "node:path"
import { fileURLToPath } from "node:url"
import { expect, test } from "@playwright/test"

const dir = path.dirname(fileURLToPath(import.meta.url))

test.describe("Background Removal E2E", () => {
  test("health check page loads", async ({ page }) => {
    await page.goto("/")
    await expect(page.getByText(/background remover/i)).toBeVisible()
    await expect(page.getByText(/перетащите/i)).toBeVisible()
  })

  test("upload and process image", async ({ page }) => {
    await page.goto("/")

    const fileInput = page.getByTestId("file-input")
    await fileInput.setInputFiles(
      path.join(dir, "fixtures", "test-photo.png")
    )

    await expect(page.getByAltText("Оригинал")).toBeVisible()

    await page.getByRole("button", { name: /удалить фон/i }).click()

    await expect(page.getByText(/сохранить/i)).toBeVisible({
      timeout: 180_000,
    })
    await expect(page.getByAltText("Результат")).toBeVisible()
  })
})
