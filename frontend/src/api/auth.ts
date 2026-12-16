import { api } from "./client";
import type { Me, User } from "./types";

export interface Credentials {
  email: string;
  password: string;
}

export interface Registration extends Credentials {
  display_name: string;
}

interface TokenResponse {
  access_token: string;
  token_type: string;
}

export const authApi = {
  login: (credentials: Credentials) => api.post<TokenResponse>("/auth/login", credentials),
  register: (data: Registration) => api.post<User>("/auth/register", data),
  me: () => api.get<Me>("/me"),
};
