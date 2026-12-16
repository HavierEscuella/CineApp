import type { ReactNode } from "react";

import { formatNumber, percent } from "../utils/format";
import { Icon } from "./Icon";
import type { IconName } from "./icons";

export type Tone = "indigo" | "sky" | "orange" | "yellow" | "muted";

/** A small rounded square with an icon, tinted by tone. */
export function IconChip({ icon, tone = "indigo" }: { icon: IconName; tone?: Tone }) {
  return (
    <span className={`icon-chip icon-chip--${tone}`}>
      <Icon name={icon} size={18} />
    </span>
  );
}

export function ProgressBar({ value, max, label }: { value: number; max: number; label: string }) {
  const done = percent(value, max);
  return (
    <div className="progress">
      <div
        className="progress__track"
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={done}
      >
        <div className="progress__fill" style={{ width: `${done}%` }} />
      </div>
      <span className="progress__text">
        {formatNumber(value)} / {formatNumber(max)} ({done}%)
      </span>
    </div>
  );
}

export function StatCard({
  label,
  value,
  hint,
  icon,
  tone,
}: {
  label: string;
  value: ReactNode;
  hint?: string;
  icon?: IconName;
  tone?: Tone;
}) {
  return (
    <div className="card stat">
      {icon && <IconChip icon={icon} tone={tone} />}
      <span className="stat__label">{label}</span>
      <strong className="stat__value">{value}</strong>
      {hint && <span className="muted">{hint}</span>}
    </div>
  );
}

export function PageHeader({ title, actions }: { title: string; actions?: ReactNode }) {
  return (
    <div className="page-header">
      <h1>{title}</h1>
      {actions && <div className="row">{actions}</div>}
    </div>
  );
}

interface Option<V extends string> {
  value: V;
  label: string;
}

/** A row of toggle buttons; used for metric and period switchers. */
export function Segmented<V extends string>({
  options,
  value,
  onChange,
  label,
}: {
  options: Option<V>[];
  value: V;
  onChange: (value: V) => void;
  label: string;
}) {
  return (
    <div className="segmented" role="group" aria-label={label}>
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          className={`segmented__item${option.value === value ? " segmented__item--active" : ""}`}
          aria-pressed={option.value === value}
          onClick={() => onChange(option.value)}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
