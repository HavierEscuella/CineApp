import type { MediaKind, PlanType, Quality } from "../api/types";
import { pluralize } from "./format";

const SECONDS_IN_MINUTE = 60;
const MINUTES_IN_HOUR = 60;

export const KIND_LABELS: Record<MediaKind, string> = { FILM: "Фільм", SERIES: "Серіал" };

export const PLAN_LABELS: Record<PlanType, string> = { FREE: "Безкоштовний", PREMIUM: "Преміум" };

export const SORT_OPTIONS = [
  { value: "NEWEST", label: "Спочатку нові" },
  { value: "RATING", label: "За рейтингом" },
  { value: "POPULAR", label: "За популярністю" },
  { value: "TITLE", label: "За назвою" },
] as const;

export const QUALITY_OPTIONS: Quality[] = ["480p", "720p", "1080p", "2160p"];

/** 132 → "2 г 12 хв". */
export function formatDuration(minutes: number): string {
  const hours = Math.floor(minutes / MINUTES_IN_HOUR);
  const rest = minutes % MINUTES_IN_HOUR;
  if (hours === 0) return `${rest} хв`;
  return rest === 0 ? `${hours} г` : `${hours} г ${rest} хв`;
}

/** 3725 → "1:02:05". */
export function formatClock(totalSeconds: number): string {
  const seconds = Math.max(0, Math.floor(totalSeconds));
  const hours = Math.floor(seconds / (SECONDS_IN_MINUTE * MINUTES_IN_HOUR));
  const minutes = Math.floor((seconds % (SECONDS_IN_MINUTE * MINUTES_IN_HOUR)) / SECONDS_IN_MINUTE);
  const rest = String(seconds % SECONDS_IN_MINUTE).padStart(2, "0");
  return hours > 0 ? `${hours}:${String(minutes).padStart(2, "0")}:${rest}` : `${minutes}:${rest}`;
}

export function qualityLabel(quality: Quality): string {
  return quality === "2160p" ? "4K" : quality;
}

export function pluralEpisodes(count: number): string {
  return pluralize(count, ["серія", "серії", "серій"]);
}
