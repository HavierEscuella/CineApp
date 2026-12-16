import { Route, Routes } from "react-router-dom";

import { AdminRoute, GuestRoute, ProtectedRoute } from "./auth/guards";
import { Layout } from "./components/Layout";
import { NotificationBell } from "./components/NotificationBell";
import { FavoritesPage } from "./pages/account/FavoritesPage";
import { HistoryPage } from "./pages/account/HistoryPage";
import { ProfilePage } from "./pages/account/ProfilePage";
import { SubscriptionPage } from "./pages/account/SubscriptionPage";
import { GenresAdminPage } from "./pages/admin/GenresAdminPage";
import { MediaAdminPage } from "./pages/admin/MediaAdminPage";
import { MediaEditorPage } from "./pages/admin/MediaEditorPage";
import { ReportsAdminPage } from "./pages/admin/ReportsAdminPage";
import { SubscriptionsAdminPage } from "./pages/admin/SubscriptionsAdminPage";
import { UsersAdminPage } from "./pages/admin/UsersAdminPage";
import { LoginPage } from "./pages/auth/LoginPage";
import { RegisterPage } from "./pages/auth/RegisterPage";
import { CatalogPage } from "./pages/catalog/CatalogPage";
import { TitlePage } from "./pages/catalog/TitlePage";
import { HomePage } from "./pages/HomePage";
import { ForbiddenPage, NotFoundPage } from "./pages/StatusPages";
import { WatchPage } from "./pages/watch/WatchPage";

export function App() {
  return (
    <Routes>
      <Route element={<GuestRoute />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout headerExtra={<NotificationBell />} />}>
          <Route index element={<HomePage />} />
          <Route path="catalog" element={<CatalogPage />} />
          <Route path="media/:id" element={<TitlePage />} />
          <Route path="watch/:id" element={<WatchPage />} />
          <Route path="favorites" element={<FavoritesPage />} />
          <Route path="history" element={<HistoryPage />} />
          <Route path="subscription" element={<SubscriptionPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="forbidden" element={<ForbiddenPage />} />
          <Route path="admin" element={<AdminRoute />}>
            <Route path="media" element={<MediaAdminPage />} />
            <Route path="media/:id" element={<MediaEditorPage />} />
            <Route path="genres" element={<GenresAdminPage />} />
            <Route path="users" element={<UsersAdminPage />} />
            <Route path="subscriptions" element={<SubscriptionsAdminPage />} />
            <Route path="reports" element={<ReportsAdminPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Route>
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  );
}
