import { Button } from "@/components/ui/button"
import type { OutputFormat } from "@/types"

type DownloadPanelProps = {
  onDownload: () => void
  onReset: () => void
  format: OutputFormat
  onFormatChange: (f: OutputFormat) => void
}

export function DownloadPanel({
  onDownload,
  onReset,
  format,
  onFormatChange,
}: DownloadPanelProps) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <Button type="button" onClick={onDownload}>
        Сохранить результат
      </Button>
      <div className="flex items-center gap-1 rounded-lg border border-border p-0.5">
        <Button
          type="button"
          variant={format === "png" ? "secondary" : "ghost"}
          size="sm"
          onClick={() => onFormatChange("png")}
        >
          PNG
        </Button>
        <Button
          type="button"
          variant={format === "webp" ? "secondary" : "ghost"}
          size="sm"
          onClick={() => onFormatChange("webp")}
        >
          WebP
        </Button>
      </div>
      <Button type="button" variant="outline" onClick={onReset}>
        Новое изображение
      </Button>
    </div>
  )
}
