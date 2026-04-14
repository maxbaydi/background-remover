import { AnimatePresence, motion } from "framer-motion"
import { useCallback, useEffect, useRef } from "react"
import { toast } from "sonner"
import { AppHeader } from "@/components/app-header"
import { DownloadPanel } from "@/components/download-panel"
import { DropZone } from "@/components/drop-zone"
import { ErrorDisplay } from "@/components/error-display"
import { ImagePreview } from "@/components/image-preview"
import { ModelSelector } from "@/components/model-selector"
import { ProcessingStatus } from "@/components/processing-status"
import { Button } from "@/components/ui/button"
import { useBackgroundRemoval } from "@/hooks/use-background-removal"
import { useFileUpload } from "@/hooks/use-file-upload"

const PROCESS_DEBOUNCE_MS = 400

export default function App() {
  const {
    imageFile,
    error: uploadError,
    handleFile,
    reset: resetUpload,
    clearError: clearUploadError,
  } = useFileUpload()
  const removal = useBackgroundRemoval()
  const lastProcessAt = useRef(0)
  const prevStatus = useRef(removal.state.status)

  const handleFileAccepted = useCallback(
    async (file: File) => {
      await handleFile(file)
    },
    [handleFile]
  )

  const handleReplaceImage = useCallback(
    async (file: File) => {
      removal.reset()
      await handleFile(file)
    },
    [handleFile, removal]
  )

  const handleProcess = useCallback(async () => {
    if (!imageFile) return
    const now = Date.now()
    if (now - lastProcessAt.current < PROCESS_DEBOUNCE_MS) return
    lastProcessAt.current = now
    await removal.processImage(imageFile.file)
  }, [imageFile, removal])

  const handleReset = useCallback(() => {
    resetUpload()
    removal.reset()
  }, [resetUpload, removal])

  const handleModelChange = useCallback(
    (modelId: string) => {
      removal.setSelectedModel(modelId)
      if (removal.state.status === "done") {
        removal.reset()
      }
    },
    [removal]
  )

  const handleDismissError = useCallback(() => {
    if (uploadError) {
      clearUploadError()
      return
    }
    removal.reset()
  }, [clearUploadError, removal, uploadError])

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && imageFile) {
        e.preventDefault()
        handleReset()
        return
      }
      if (
        e.key === "Enter" &&
        imageFile &&
        removal.state.status !== "processing" &&
        removal.state.status !== "done"
      ) {
        e.preventDefault()
        void handleProcess()
      }
    }
    window.addEventListener("keydown", onKeyDown)
    return () => window.removeEventListener("keydown", onKeyDown)
  }, [imageFile, removal.state.status, handleProcess, handleReset])

  useEffect(() => {
    const s = removal.state.status
    if (prevStatus.current === "processing" && s === "done") {
      toast.success("Фон удалён")
    }
    if (s === "error" && removal.state.error) {
      toast.error(removal.state.error)
    }
    prevStatus.current = s
  }, [removal.state.status, removal.state.error])

  const isProcessing = removal.state.status === "processing"
  const isDone = removal.state.status === "done"
  const errMsg = removal.state.error || ""
  const hasError = Boolean(errMsg)

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <AppHeader />

      <main className="container mx-auto max-w-4xl flex-1 px-4 py-8">
        <AnimatePresence mode="wait">
          {!imageFile ? (
            <motion.div
              key="drop"
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              className="space-y-4"
              transition={{ duration: 0.25 }}
            >
              {uploadError ? (
                <ErrorDisplay
                  message={uploadError}
                  onDismiss={handleDismissError}
                />
              ) : null}
              <DropZone
                onFileAccepted={handleFileAccepted}
                disabled={isProcessing}
              />
            </motion.div>
          ) : (
            <motion.div
              key="preview"
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              className="space-y-6"
              transition={{ duration: 0.25 }}
            >
              <ImagePreview
                originalUrl={imageFile.preview}
                resultUrl={removal.result?.url ?? null}
                onReplace={handleReplaceImage}
                disabled={isProcessing}
              />

              {hasError ? (
                <ErrorDisplay message={errMsg} onDismiss={handleDismissError} />
              ) : null}

              <ProcessingStatus
                status={removal.state.status}
                step={removal.processingStep}
              />

              <div className="flex flex-wrap items-center gap-4">
                <ModelSelector
                  models={removal.models}
                  selected={removal.selectedModel}
                  onSelect={handleModelChange}
                  disabled={isProcessing}
                />

                {!isDone && !isProcessing ? (
                  <Button type="button" onClick={() => void handleProcess()}>
                    Удалить фон
                  </Button>
                ) : null}

                {isDone ? (
                  <DownloadPanel
                    onDownload={removal.downloadResult}
                    onReset={handleReset}
                    format={removal.outputFormat}
                    onFormatChange={removal.setOutputFormat}
                  />
                ) : null}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </div>
  )
}
