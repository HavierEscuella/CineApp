import { Navigate, Outlet, useLocation } from "react-router-dom";

import { Loader } from "../components/Loader";
import { ThemeToggle } from "../theme/ThemeToggle";
import { useAuth } from "./useAuth";

/** Lets only authenticated users through; others go to the login page. */
export function ProtectedRoute() {
  const { user, isLoading } = useAuth();
  const location = useLocation();
  if (isLoading) return <Loader />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <Outlet />;
}

/** Lets only administrators through; other users see the 403 page. */
export function AdminRoute() {
  const { isAdmin } = useAuth();
  if (!isAdmin) return <Navigate to="/forbidden" replace />;
  return <Outlet />;
}

/**
 * Keeps logged-in users away from login and register pages. It also does the redirect after a
 * successful login (back to the page that asked for it) or registration (to fill in the profile).
 */
export function GuestRoute() {
  const { user, isLoading } = useAuth();
  const location = useLocation();
  if (isLoading) return <Loader />;
  if (user) {
    const from = (location.state as { from?: string } | null)?.from;
    const target = location.pathname === "/register" ? "/profile" : (from ?? "/");
    return <Navigate to={target} replace />;
  }
  return (
    <>
      <div className="corner-actions">
        <ThemeToggle />
      </div>
      <Outlet />
    </>
  );
}
