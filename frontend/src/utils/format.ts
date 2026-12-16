const DAY_MS = 24 * 60 * 60 * 1000;

const numberFormat = new Intl.NumberFormat("uk-UA", { maximumFractionDigits: 1 });
const dateFormat = new Intl.DateTimeFormat("uk-UA", {
  day: "numeric",
  month: "short",
  year: "numeric",
});
const dateTimeFormat = new Intl.DateTimeFormat("uk-UA", {
  day: "numeric",
  month: "short",
  hour: "2-digit",
  minute: "2-digit",
});

export function formatNumber(value: number): string {
  return numberFormat.format(value);
}

/** The API sends naive UTC datetimes; mark them as UTC before showing local time. */
export function parseApiDate(value: string): Date {
  if (/^\d{4}-\d{2}-\d{2}$/.test(value)) return new Date(`${value}T00:00:00`);
  return new Date(/[zZ]|[+-]\d{2}:\d{2}$/.test(value) ? value : `${value}Z`);
}

export function formatDate(value: string): string {
  return dateFormat.format(parseApiDate(value));
}

export function formatDateTime(value: string): string {
  return dateTimeFormat.format(parseApiDate(value));
}

/** Local calendar date as YYYY-MM-DD. */
export function isoDate(date: Date): string {
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${month}-${day}`;
}

export function addDays(date: Date, days: number): Date {
  return new Date(date.getTime() + days * DAY_MS);
}

/** Monday = 0 ... Sunday = 6, as in the API. */
export function weekdayIndex(date: Date): number {
  return (date.getDay() + 6) % 7;
}

export function startOfWeek(date: Date): Date {
  const start = addDays(date, -weekdayIndex(date));
  start.setHours(0, 0, 0, 0);
  return start;
}

export function daysBetween(from: Date, to: Date): number {
  const start = new Date(from);
  const end = new Date(to);
  start.setHours(0, 0, 0, 0);
  end.setHours(0, 0, 0, 0);
  return Math.round((end.getTime() - start.getTime()) / DAY_MS);
}

export function percent(value: number, total: number): number {
  if (total <= 0) return 0;
  return Math.min(100, Math.round((value / total) * 100));
}

const DEFAULT_DAYS = 30;

export function defaultPeriod(days = DEFAULT_DAYS): { from: string; to: string } {
  const today = new Date();
  return { from: isoDate(addDays(today, -(days - 1))), to: isoDate(today) };
}

/** Ukrainian plural form: pluralize(2, ["коло", "кола", "кіл"]) → "2 кола". */
export function pluralize(count: number, [one, few, many]: [string, string, string]): string {
  const mod10 = count % 10;
  const mod100 = count % 100;
  let word = many;
  if (mod10 === 1 && mod100 !== 11) word = one;
  else if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) word = few;
  return `${count} ${word}`;
}
