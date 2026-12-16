import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../App";
import {
  FILM,
  FILM_DETAIL,
  FREE_PLAN,
  FREE_SUBSCRIPTION,
  NO_NOTIFICATIONS,
  PREMIUM_FILM,
  PREMIUM_PLAN,
  SERIES_DETAIL,
} from "../test/fixtures";
import { errorResponse, loginAs, mockApi, renderApp, TEST_USER } from "../test/utils";

const BASE = { "GET /me": TEST_USER, "GET /notifications": NO_NOTIFICATIONS };
const FILTERS = {
  genres: [{ id: 1, name: "Драма" }],
  countries: ["США"],
  min_year: 1990,
  max_year: 2024,
};

describe("catalog", () => {
  it("shows posters and sends the chosen filters to the API", async () => {
    loginAs();
    const calls: URL[] = [];
    mockApi({
      ...BASE,
      "GET /catalog/filters": FILTERS,
      "GET /media": (url: URL) => {
        calls.push(url);
        return { items: [FILM, PREMIUM_FILM], total: 2 };
      },
    });
    renderApp(<App />, { route: "/catalog" });

    expect(await screen.findByText("Паразити")).toBeInTheDocument();
    expect(screen.getByText("Дюна")).toBeInTheDocument();
    await userEvent.selectOptions(await screen.findByLabelText("Тип"), "SERIES");

    await waitFor(() =>
      expect(calls.some((url) => url.searchParams.get("kind") === "SERIES")).toBe(true),
    );
  });

  it("tells when nothing matches", async () => {
    loginAs();
    mockApi({
      ...BASE,
      "GET /catalog/filters": FILTERS,
      "GET /media": { items: [], total: 0 },
    });
    renderApp(<App />, { route: "/catalog" });

    expect(await screen.findByText(/Нічого не знайдено/)).toBeInTheDocument();
  });
});

describe("title page", () => {
  it("shows a film with duration and toggles favourite", async () => {
    loginAs();
    const methods: string[] = [];
    mockApi({
      ...BASE,
      "GET /media/10": FILM_DETAIL,
      "PUT /me/favorites/10": (_url: URL, init: RequestInit) => {
        methods.push(init.method ?? "");
        return new Response(null, { status: 204 });
      },
    });
    renderApp(<App />, { route: "/media/10" });

    expect(await screen.findByRole("heading", { name: "Паразити" })).toBeInTheDocument();
    expect(screen.getByText(/2 г 12 хв/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /У вибране/ }));

    await waitFor(() => expect(methods).toEqual(["PUT"]));
  });

  it("lists seasons and episodes of a series", async () => {
    loginAs();
    mockApi({ ...BASE, "GET /media/20": SERIES_DETAIL });
    renderApp(<App />, { route: "/media/20" });

    expect(await screen.findByText("Сезон 1")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Етюд у рожевих тонах/ })).toHaveAttribute(
      "href",
      "/watch/20?episode=101",
    );
  });

  it("offers to continue from the saved position", async () => {
    loginAs();
    const viewer = {
      is_favorite: false,
      my_rating: 8,
      resume_episode_id: null,
      resume_position_sec: 125,
    };
    mockApi({ ...BASE, "GET /media/10": { ...FILM_DETAIL, viewer } });
    renderApp(<App />, { route: "/media/10" });

    expect(await screen.findByRole("button", { name: /Продовжити з 2:05/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Оцінка 8", pressed: true })).toBeInTheDocument();
  });
});

describe("watch page", () => {
  it("offers Premium when the title is closed for the free plan", async () => {
    loginAs();
    mockApi({
      ...BASE,
      "POST /playback/start": errorResponse(403, "«Дюна» is available with a Premium subscription"),
    });
    renderApp(<App />, { route: "/watch/11" });

    expect(await screen.findByRole("alert")).toHaveTextContent("«Дюна» доступний з Преміум");
    expect(screen.getByRole("link", { name: "Оформити Преміум" })).toBeInTheDocument();
  });
});

describe("subscription page", () => {
  it("compares plans and shows the declined payment error", async () => {
    loginAs();
    mockApi({
      ...BASE,
      "GET /plans": [FREE_PLAN, PREMIUM_PLAN],
      "GET /me/subscription": FREE_SUBSCRIPTION,
      "GET /me/payments": [],
      "POST /me/subscription": errorResponse(400, "Payment failed: card declined"),
    });
    renderApp(<App />, { route: "/subscription" });

    expect(await screen.findByText("Ваш тариф")).toBeInTheDocument();
    expect(screen.getByText("199 грн / 30 днів")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Підписатися" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Оплату відхилено банком");
  });
});
