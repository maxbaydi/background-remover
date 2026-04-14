import path from "path"
import { fileURLToPath } from "url"
import { defineConfig, devices } from "@playwright/test"

const dir = path.dirname(fileURLToPath(import.meta.url))
const repoRoot = path.join(dir, "..")
const backendDir = path.join(repoRoot, "backend")
const py = path.join(backendDir, ".venv", "Scripts", "python.exe")

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  retries: 1,
  timeout: 180_000,
  use: {
    baseURL: "http://127.0.0.1:5173",
    trace: "on-first-retry",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: [
    {
      command: `"${py}" -m uvicorn app.main:app --host 127.0.0.1 --port 8000`,
      cwd: backendDir,
      port: 8000,
      reuseExistingServer: true,
      timeout: 120_000,
      env: {
        ...process.env,
        PRELOAD_MODEL_ON_STARTUP: "false",
        DEFAULT_MODEL: "u2net",
      },
    },
    {
      command: "npm run dev -- --host 127.0.0.1 --port 5173",
      cwd: dir,
      port: 5173,
      reuseExistingServer: true,
      timeout: 90_000,
    },
  ],
})
