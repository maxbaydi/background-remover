import { motion } from "framer-motion"
import type { ProcessingState } from "@/types"

type ProcessingStatusProps = {
  status: ProcessingState["status"]
}

export function ProcessingStatus({ status }: ProcessingStatusProps) {
  if (status !== "processing") {
    return null
  }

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
      <p className="text-sm font-medium text-foreground">Удаляем фон…</p>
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
