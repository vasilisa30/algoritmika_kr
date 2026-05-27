import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AuthProvider, useAuth } from "../../context/AuthContext";

function renderAuthHook() {
  return renderHook(() => useAuth(), {
    wrapper: ({ children }) => <AuthProvider>{children}</AuthProvider>,
  });
}

describe("AuthContext (интеграционный)", () => {
  it("восстанавливает сессию из localStorage", () => {
    localStorage.setItem("algoritmika_token", "student:5");
    localStorage.setItem("algoritmika_role", "student");
    localStorage.setItem(
      "algoritmika_user",
      JSON.stringify({ id: 5, full_name: "Анна" })
    );
    localStorage.setItem(
      "algoritmika_student",
      JSON.stringify({ id: 5, full_name: "Анна" })
    );

    const { result } = renderAuthHook();

    expect(result.current.isAuthenticated).toBe(true);
    expect(result.current.student?.full_name).toBe("Анна");
  });

  it("login сохраняет данные в localStorage", () => {
    const { result } = renderAuthHook();

    act(() => {
      result.current.login({
        token: "teacher:2",
        role: "teacher",
        user: { id: 2, full_name: "Пётр" },
      });
    });

    expect(result.current.isTeacher).toBe(true);
    expect(localStorage.getItem("algoritmika_token")).toBe("teacher:2");
    expect(localStorage.getItem("algoritmika_role")).toBe("teacher");
    expect(JSON.parse(localStorage.getItem("algoritmika_user"))).toEqual({
      id: 2,
      full_name: "Пётр",
    });
  });

  it("logout очищает localStorage", () => {
    localStorage.setItem("algoritmika_token", "student:1");
    localStorage.setItem("algoritmika_role", "student");
    localStorage.setItem("algoritmika_user", JSON.stringify({ id: 1 }));

    const { result } = renderAuthHook();

    act(() => {
      result.current.logout();
    });

    expect(result.current.isAuthenticated).toBe(false);
    expect(localStorage.getItem("algoritmika_token")).toBeNull();
    expect(localStorage.getItem("algoritmika_user")).toBeNull();
  });
});
