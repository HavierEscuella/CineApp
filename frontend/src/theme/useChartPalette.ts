import { CHART_PALETTES, type ChartPalette } from "./chartPalette";
import { useTheme } from "./useTheme";

export function useChartPalette(): ChartPalette {
  return CHART_PALETTES[useTheme().theme];
}
