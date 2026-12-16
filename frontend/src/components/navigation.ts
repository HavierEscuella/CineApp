import type { IconName } from "./icons";

export interface NavItem {
  to: string;
  label: string;
  icon: IconName;
}

export const USER_NAV: NavItem[] = [
  { to: "/", label: "Головна", icon: "home" },
  { to: "/catalog", label: "Каталог", icon: "film" },
  { to: "/favorites", label: "Вибране", icon: "heart" },
  { to: "/history", label: "Історія", icon: "history" },
  { to: "/subscription", label: "Підписка", icon: "crown" },
  { to: "/profile", label: "Профіль", icon: "user" },
];

export const ADMIN_NAV: NavItem[] = [
  { to: "/admin/media", label: "Фільми й серіали", icon: "tv" },
  { to: "/admin/genres", label: "Жанри", icon: "list" },
  { to: "/admin/users", label: "Користувачі", icon: "users" },
  { to: "/admin/subscriptions", label: "Підписки", icon: "card" },
  { to: "/admin/reports", label: "Звіти", icon: "report" },
];
