import { createContext } from "react";

import type { Credentials, Registration } from "../api/auth";
import type { Me } from "../api/types";

export interface AuthState {
  user: Me | null;
  isLoading: boolean;
  isAdmin: boolean;
  login: (credentials: Credentials) => Promise<void>;
  register: (data: Registration) => Promise<void>;
  logout: () => void;
  refresh: () => Promise<void>;
}

export const AuthContext = createContext<AuthState | null>(null);
