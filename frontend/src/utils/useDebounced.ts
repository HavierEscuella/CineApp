import { useEffect, useState } from "react";

const DEFAULT_DELAY_MS = 300;

/** Returns `value` only after it has stopped changing for `delay` milliseconds. */
export function useDebounced<T>(value: T, delay = DEFAULT_DELAY_MS): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);
  return debounced;
}
