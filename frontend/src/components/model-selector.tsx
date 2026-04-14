import { useMemo } from "react"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
} from "@/components/ui/select"
import type { ModelInfo } from "@/types"

type ModelSelectorProps = {
  models: ModelInfo[]
  selected: string
  onSelect: (id: string) => void
  disabled: boolean
}

const PLACEHOLDER = "Выберите модель"

export function ModelSelector({
  models,
  selected,
  onSelect,
  disabled,
}: ModelSelectorProps) {
  const selectedName = useMemo(
    () => models.find((m) => m.id === selected)?.name ?? PLACEHOLDER,
    [models, selected]
  )

  return (
    <Select
      value={selected}
      onValueChange={(value) => {
        if (value) onSelect(value)
      }}
      disabled={disabled}
    >
      <SelectTrigger
        className="w-[min(100%,280px)]"
        aria-label="Модель сегментации"
      >
        <span className="flex flex-1 truncate text-left">{selectedName}</span>
      </SelectTrigger>
      <SelectContent>
        {models.map((m) => (
          <SelectItem key={m.id} value={m.id}>
            {m.name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}
