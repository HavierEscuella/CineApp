import { describe, expect, it, vi } from "vitest";

import { ApiError, api, buildUrl, tokenStorage } from "./client";
import { translateDetail, translateIssue } from "./errorMessages";

describe("buildUrl", () => {
  it("skips empty values and encodes the rest", () => {
    expect(buildUrl("/media", { q: "дюна", kind: "", year: undefined, limit: 5 })).toBe(
      "/api/media?q=%D0%B4%D1%8E%D0%BD%D0%B0&limit=5",
    );
  });
});

describe("api client", () => {
  it("adds the bearer token and parses JSON", async () => {
    tokenStorage.set("abc");
    const spy = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValue(new Response(JSON.stringify({ ok: true }), { status: 200 }));

    const result = await api.get<{ ok: boolean }>("/health");

    expect(result.ok).toBe(true);
    const headers = spy.mock.calls[0][1]?.headers as Record<string, string>;
    expect(headers.Authorization).toBe("Bearer abc");
  });

  it("turns error bodies into translated ApiError", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(
      async () =>
        new Response(JSON.stringify({ detail: "Invalid email or password" }), { status: 401 }),
    );

    await expect(api.post("/auth/login", {})).rejects.toMatchObject({
      status: 401,
      message: "Невірний email або пароль",
    });
    await expect(api.post("/auth/login", {})).rejects.toBeInstanceOf(ApiError);
  });
});

describe("error messages", () => {
  it("translates cinema specific errors", () => {
    expect(translateDetail("«Дюна» is available with a Premium subscription")).toBe(
      "«Дюна» доступний з Преміум",
    );
    expect(translateDetail("Payment failed: card declined")).toBe(
      "Оплату відхилено банком. Перевірте картку",
    );
    expect(translateDetail("Title 7 not found")).toBe("Фільм або серіал не знайдено");
    expect(translateDetail("Something odd")).toBe("Something odd");
  });

  it("names the field of a validation issue", () => {
    expect(translateIssue(["body", "score"], "Input should be less than or equal to 10")).toBe(
      "Оцінка: має бути не більше 10",
    );
  });
});
