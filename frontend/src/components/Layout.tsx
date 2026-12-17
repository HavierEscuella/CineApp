import { useState, type ReactNode } from "react";
import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth/useAuth";
import { ThemeToggle } from "../theme/ThemeToggle";
import { Icon } from "./Icon";
import { ADMIN_NAV, USER_NAV, type NavItem } from "./navigation";

function NavGroup({ items, onNavigate }: { items: NavItem[]; onNavigate: () => void }) {
  return (
    <>
      {items.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          end={item.to === "/"}
          className={({ isActive }) => `nav__link${isActive ? " nav__link--active" : ""}`}
          onClick={onNavigate}
        >
          <Icon name={item.icon} />
          {item.label}
        </NavLink>
      ))}
    </>
  );
}

export function Layout({ headerExtra }: { headerExtra?: ReactNode }) {
  const { user, isAdmin, logout } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);
  const closeMenu = () => setMenuOpen(false);

  return (
    <div className="app">
      <header className="header">
        <button
          type="button"
          className="icon-button header__burger"
          aria-label="Меню"
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((open) => !open)}
        >
          <Icon name="menu" />
        </button>
        <span className="header__brand">
          <span className="header__logo">
            <Icon name="film" size={18} />
          </span>
          CineApp
        </span>
        <div className="header__actions">
          <ThemeToggle />
          {headerExtra}
          <span className="header__user">{user?.display_name}</span>
          <button type="button" className="btn btn--ghost" onClick={logout}>
            Вийти
          </button>
        </div>
      </header>
      <nav className={`nav${menuOpen ? " nav--open" : ""}`} aria-label="Основна навігація">
        <NavGroup items={USER_NAV} onNavigate={closeMenu} />
        {isAdmin && (
          <>
            <span className="nav__title">Адміністрування</span>
            <NavGroup items={ADMIN_NAV} onNavigate={closeMenu} />
          </>
        )}
      </nav>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
