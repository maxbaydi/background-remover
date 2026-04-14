import { AnimatePresence, motion } from "framer-motion"
import type { ProcessingState, ProcessingStep } from "@/types"

type ProcessingStatusProps = {
  status: ProcessingState["status"]
  step?: ProcessingStep | null
}

export function ProcessingStatus({ status, step }: ProcessingStatusProps) {
  if (status !== "processing") {
    return null
  }

  const message = step?.message ?? "Удаляем фон…"

  return (
    <div
      className="flex flex-col items-center gap-3 py-4"
      role="status"
      aria-live="polite"
    >
      <motion.div
        className="size-10 rounded-full border-2 border-primary border-t-transparent"
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 0.9, ease: "linear" }}
      />
      <AnimatePresence mode="wait">
        <motion.p
          key={message}
          className="text-sm font-medium text-foreground"
          initial={{ opacity: 0, y: 4 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -4 }}
          transition={{ duration: 0.18 }}
        >
          {message}
        </motion.p>
      </AnimatePresence>
      <div className="h-1 w-full max-w-xs overflow-hidden rounded-full bg-muted">
        <motion.div
          className="h-full bg-primary"
          initial={{ width: "15%" }}
          animate={{ width: ["15%", "85%", "40%", "100%"] }}
          transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
        />
      </div>
    </div>
  )
}
