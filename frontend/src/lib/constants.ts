const RAW = import.meta.env.VITE_API_URL?.trim() ?? ""

function resolveApiBase(raw: string): string {
  const trimmed = raw.replace(/\/$/, "")
  if (!trimmed) return "/api"
  return trimmed.endsWith("/api") ? trimmed : `${trimmed}/api`
}

export const API_BASE_URL = resolveApiBase(RAW)

export const ACCEPTED_IMAGE_TYPES: Record<string, string[]> = {
  "image/png": [".png"],
  "image/jpeg": [".jpg", ".jpeg"],
  "image/webp": [".webp"],
  "image/bmp": [".bmp"],
  "image/tiff": [".tiff", ".tif"],
}

export const MAX_FILE_SIZE_MB = 20
export const MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
