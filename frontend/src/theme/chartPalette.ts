import type { Theme } from "./themeStore";

/** Recharts takes colours as SVG attributes, where CSS variables do not work. */
export interface ChartPalette {
  series: string[];
  grid: string;
  axis: string;
  tooltip: { background: string; border: string; color: string };
}

export const CHART_PALETTES: Record<Theme, ChartPalette> = {
  light: {
    series: ["#e11d48", "#0ea5e9", "#ea580c", "#16a34a", "#db2777"],
    grid: "#e6e8ef",
    axis: "#6b7280",
    tooltip: { background: "#ffffff", border: "#e6e8ef", color: "#111827" },
  },
  dark: {
    series: ["#fb7185", "#a78bfa", "#fb923c", "#60a5fa", "#f472b6"],
    grid: "#1e293b",
    axis: "#94a3b8",
    tooltip: { background: "#111a2e", border: "#1e293b", color: "#e2e8f0" },
  },
};
