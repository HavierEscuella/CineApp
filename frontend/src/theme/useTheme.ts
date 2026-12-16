import { useSyncExternalStore } from "react";

import { themeStore, type Theme } from "./themeStore";

export function useTheme(): { theme: Theme; toggle: () => void } {
  const theme = useSyncExternalStore(themeStore.subscribe, themeStore.get);
  return { theme, toggle: () => themeStore.set(theme === "dark" ? "light" : "dark") };
}
