import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import type { ModelInfo } from "@/types"

type ModelSelectorProps = {
  models: ModelInfo[]
  selected: string
  onSelect: (id: string) => void
  disabled: boolean
}

export function ModelSelector({
  models,
  selected,
  onSelect,
  disabled,
}: ModelSelectorProps) {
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
        <SelectValue placeholder="Выберите модель" />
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
