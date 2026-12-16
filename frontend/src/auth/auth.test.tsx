import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../App";
import { errorResponse, loginAs, mockApi, renderApp, TEST_USER } from "../test/utils";
import { NO_NOTIFICATIONS } from "../test/fixtures";

describe("authentication", () => {
  it("sends guests to the login page", async () => {
    mockApi({});
    renderApp(<App />, { route: "/catalog" });

    expect(await screen.findByRole("heading", { name: "Вхід у CineApp" })).toBeInTheDocument();
  });

  it("shows the translated error for a wrong password", async () => {
    mockApi({ "POST /auth/login": errorResponse(401, "Invalid email or password") });
    renderApp(<App />, { route: "/login" });

    await userEvent.type(screen.getByLabelText("Email"), "a@b.c");
    await userEvent.type(screen.getByLabelText("Пароль"), "password1");
    await userEvent.click(screen.getByRole("button", { name: "Увійти" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Невірний email або пароль");
  });

  it("logs in and opens the home page", async () => {
    mockApi({
      "POST /auth/login": { access_token: "t", token_type: "bearer" },
      "GET /me": TEST_USER,
      "GET /me/history": [],
      "GET /recommendations": [],
      "GET /media": { items: [], total: 0 },
      "GET /notifications": NO_NOTIFICATIONS,
    });
    renderApp(<App />, { route: "/login" });

    await userEvent.type(screen.getByLabelText("Email"), "user@example.com");
    await userEvent.type(screen.getByLabelText("Пароль"), "password123");
    await userEvent.click(screen.getByRole("button", { name: "Увійти" }));

    expect(await screen.findByRole("heading", { name: "Вітаємо, Олена!" })).toBeInTheDocument();
  });

  it("shows the 403 page to a regular user on admin routes", async () => {
    loginAs();
    mockApi({ "GET /me": TEST_USER, "GET /notifications": NO_NOTIFICATIONS });
    renderApp(<App />, { route: "/admin/reports" });

    await waitFor(() => expect(screen.getByText(/Доступ заборонено/)).toBeInTheDocument());
  });

  it("lets an administrator see the admin menu", async () => {
    loginAs();
    mockApi({
      "GET /me": { ...TEST_USER, role: "ADMIN" },
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /media": { items: [], total: 0 },
    });
    renderApp(<App />, { route: "/admin/media" });

    expect(await screen.findByRole("link", { name: /Звіти/ })).toBeInTheDocument();
  });
});
