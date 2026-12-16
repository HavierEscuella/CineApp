import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { App } from "../App";
import { NO_NOTIFICATIONS, REPORT } from "../test/fixtures";
import { loginAs, mockApi, renderApp, TEST_USER } from "../test/utils";

const ADMIN = { ...TEST_USER, role: "ADMIN" as const };

describe("admin", () => {
  it("renders a report as a table with the common {columns, rows, chart} shape", async () => {
    loginAs();
    mockApi({
      "GET /me": ADMIN,
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /reports/popular-titles": REPORT,
    });
    renderApp(<App />, { route: "/admin/reports" });

    expect(await screen.findByRole("heading", { name: REPORT.title })).toBeInTheDocument();
    expect(screen.getByRole("columnheader", { name: "Переглядів" })).toBeInTheDocument();
    expect(screen.getByRole("cell", { name: "Фільм" })).toBeInTheDocument();
  });

  it("does not let an admin change their own role", async () => {
    loginAs();
    mockApi({
      "GET /me": ADMIN,
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /admin/users": { items: [ADMIN], total: 1 },
    });
    renderApp(<App />, { route: "/admin/users" });

    expect(await screen.findByLabelText(`Роль ${ADMIN.email}`)).toBeDisabled();
  });
});
