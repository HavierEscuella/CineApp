import type { MediaFilters } from "../api/catalog";
import type { Period } from "../api/types";

/** Query keys in one place so mutations can invalidate exactly what they change. */
export const keys = {
  me: ["me"] as const,
  genres: ["genres"] as const,
  filters: ["catalog", "filters"] as const,
  search: (filters: MediaFilters) => ["catalog", "search", filters] as const,
  media: (id: number) => ["media", id] as const,
  recommendations: ["recommendations"] as const,
  history: ["history"] as const,
  favorites: ["favorites"] as const,
  plans: ["plans"] as const,
  subscription: ["subscription"] as const,
  payments: ["payments"] as const,
  notifications: ["notifications"] as const,
  users: ["admin", "users"] as const,
  adminSubscriptions: ["admin", "subscriptions"] as const,
  report: (name: string, period: Period) => ["reports", name, period] as const,
};
