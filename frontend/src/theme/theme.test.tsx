import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../App";
import { loginAs, mockApi, renderApp } from "../test/utils";
import { themeStore } from "./themeStore";

describe("theme switch", () => {
  it("switches between light and dark and remembers the choice", async () => {
    themeStore.set("light");
    mockApi({ "GET /me": loginAs(), "GET /notifications": { items: [], total: 0, unread: 0 } });
    renderApp(<App />);

    await userEvent.click(await screen.findByRole("button", { name: "Увімкнути темну тему" }));
    expect(document.documentElement.dataset.theme).toBe("dark");
    expect(localStorage.getItem("cineapp.theme")).toBe("dark");

    await userEvent.click(screen.getByRole("button", { name: "Увімкнути світлу тему" }));
    expect(document.documentElement.dataset.theme).toBe("light");
    expect(localStorage.getItem("cineapp.theme")).toBe("light");
  });

  it("is available on the login page too", async () => {
    themeStore.set("dark");
    renderApp(<App />, { route: "/login" });

    expect(
      await screen.findByRole("button", { name: "Увімкнути світлу тему" }),
    ).toBeInTheDocument();
  });
});
