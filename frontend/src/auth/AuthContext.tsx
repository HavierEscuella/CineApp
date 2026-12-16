import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { useQueryClient } from "@tanstack/react-query";

import { authApi, type Credentials, type Registration } from "../api/auth";
import { onUnauthorized, tokenStorage } from "../api/client";
import type { Me } from "../api/types";
import { AuthContext, type AuthState } from "./authContextValue";

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [user, setUser] = useState<Me | null>(null);
  const [isLoading, setIsLoading] = useState(() => tokenStorage.get() !== null);

  const logout = useCallback(() => {
    tokenStorage.clear();
    setUser(null);
    queryClient.clear();
  }, [queryClient]);

  const refresh = useCallback(async () => {
    if (!tokenStorage.get()) return;
    try {
      setUser(await authApi.me());
    } catch {
      logout();
    } finally {
      setIsLoading(false);
    }
  }, [logout]);

  useEffect(() => {
    onUnauthorized(logout);
    void refresh();
    return () => onUnauthorized(null);
  }, [logout, refresh]);

  const login = useCallback(async (credentials: Credentials) => {
    const { access_token } = await authApi.login(credentials);
    tokenStorage.set(access_token);
    setUser(await authApi.me());
  }, []);

  const register = useCallback(
    async (data: Registration) => {
      await authApi.register(data);
      await login({ email: data.email, password: data.password });
    },
    [login],
  );

  const value = useMemo<AuthState>(
    () => ({
      user,
      isLoading,
      isAdmin: user?.role === "ADMIN",
      login,
      register,
      logout,
      refresh,
    }),
    [user, isLoading, login, register, logout, refresh],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
