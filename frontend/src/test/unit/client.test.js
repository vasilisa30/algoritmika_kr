import { beforeEach, describe, expect, it, vi } from "vitest";
import { getAuthHeaders, login } from "../../api/client";

describe("api/client (модульный)", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("getAuthHeaders добавляет токен авторизации", () => {
    expect(getAuthHeaders("secret-token")).toEqual({
      "Content-Type": "application/json",
      Authorization: "Token secret-token",
    });
  });

  it("login выбрасывает ошибку с detail из ответа API", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 400,
        text: async () => JSON.stringify({ detail: "Неверный пароль" }),
      })
    );

    await expect(login("user", "bad")).rejects.toThrow("Неверный пароль");
    expect(fetch).toHaveBeenCalledWith(
      "/api/auth/login/",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ username: "user", password: "bad", role: "student" }),
      })
    );
  });

  it("login возвращает распарсенный JSON при успехе", async () => {
    const payload = { token: "student:1", role: "student", user: { id: 1 } };
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        text: async () => JSON.stringify(payload),
      })
    );

    await expect(login("user", "ok")).resolves.toEqual(payload);
  });
});
