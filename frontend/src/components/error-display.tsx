import { AnimatePresence, motion } from "framer-motion"
import { AlertCircle } from "lucide-react"
import { Button } from "@/components/ui/button"

type ErrorDisplayProps = {
  message: string
  onDismiss: () => void
}

export function ErrorDisplay({ message, onDismiss }: ErrorDisplayProps) {
  return (
    <AnimatePresence>
      {message ? (
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          className="flex items-start gap-3 rounded-lg border border-destructive/40 bg-destructive/10 px-4 py-3 text-destructive"
          role="alert"
        >
          <AlertCircle className="mt-0.5 size-5 shrink-0" />
          <p className="flex-1 text-sm">{message}</p>
          <Button type="button" variant="ghost" size="sm" onClick={onDismiss}>
            Закрыть
          </Button>
        </motion.div>
      ) : null}
    </AnimatePresence>
  )
}
