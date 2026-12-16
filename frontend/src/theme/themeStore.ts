/** The colour theme: chosen by the user, remembered in localStorage, applied as <html data-theme>. */

export type Theme = "light" | "dark";

const STORAGE_KEY = "cineapp.theme";
const listeners = new Set<() => void>();

function isTheme(value: unknown): value is Theme {
  return value === "light" || value === "dark";
}

function systemTheme(): Theme {
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function readTheme(): Theme {
  const stored = localStorage.getItem(STORAGE_KEY);
  return isTheme(stored) ? stored : systemTheme();
}

function apply(theme: Theme): void {
  document.documentElement.dataset.theme = theme;
}

let current: Theme = readTheme();
apply(current);

export const themeStore = {
  get: (): Theme => current,
  subscribe(listener: () => void): () => void {
    listeners.add(listener);
    return () => listeners.delete(listener);
  },
  set(theme: Theme): void {
    current = theme;
    localStorage.setItem(STORAGE_KEY, theme);
    apply(theme);
    listeners.forEach((listener) => listener());
  },
};
