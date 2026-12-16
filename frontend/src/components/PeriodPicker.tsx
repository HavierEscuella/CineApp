import type { Period } from "../api/types";

interface Props {
  value: Required<Period>;
  onChange: (period: Required<Period>) => void;
}

export function PeriodPicker({ value, onChange }: Props) {
  return (
    <div className="row period-picker">
      <label className="field">
        З
        <input
          type="date"
          value={value.from}
          max={value.to}
          onChange={(event) =>
            event.target.value && onChange({ ...value, from: event.target.value })
          }
        />
      </label>
      <label className="field">
        По
        <input
          type="date"
          value={value.to}
          min={value.from}
          onChange={(event) => event.target.value && onChange({ ...value, to: event.target.value })}
        />
      </label>
    </div>
  );
}
