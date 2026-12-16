import { render } from "@testing-library/react";
import { QueryClient } from "@tanstack/react-query";
import type { ReactElement } from "react";
import { MemoryRouter } from "react-router-dom";
import { vi } from "vitest";

import type { Me } from "../api/types";
import { AppProviders } from "../providers";
import { ROUTER_FUTURE } from "../queryClient";

export type Handler = (url: URL, init: RequestInit) => unknown;

/** Replaces fetch with a router of "METHOD /path" → handler returning the JSON body. */
export function mockApi(routes: Record<string, Handler | unknown>) {
  const spy = vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init = {}) => {
    const url = new URL(String(input), "http://localhost");
    const key = `${init.method ?? "GET"} ${url.pathname.replace(/^\/api/, "")}`;
    if (!(key in routes)) {
      return new Response(JSON.stringify({ detail: `No mock for ${key}` }), { status: 404 });
    }
    const route = routes[key];
    const result = typeof route === "function" ? (route as Handler)(url, init) : route;
    if (result instanceof Response) return result;
    return new Response(JSON.stringify(result), { status: 200 });
  });
  return spy;
}

export function errorResponse(status: number, detail: string): Response {
  return new Response(JSON.stringify({ detail }), { status });
}

export const TEST_USER: Me = {
  id: 1,
  email: "user@example.com",
  display_name: "Олена",
  role: "USER",
  created_at: "2026-11-01T10:00:00",
  profile: null,
};

export function loginAs(user: Me = TEST_USER): Me {
  localStorage.setItem("cineapp.token", "test-token");
  return user;
}

export function renderApp(ui: ReactElement, { route = "/" }: { route?: string } = {}) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <MemoryRouter initialEntries={[route]} future={ROUTER_FUTURE}>
      <AppProviders client={client}>{ui}</AppProviders>
    </MemoryRouter>,
  );
}
