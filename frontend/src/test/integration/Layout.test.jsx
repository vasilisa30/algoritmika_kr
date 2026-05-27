import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";
import Layout from "../../components/Layout";
import { AuthProvider } from "../../context/AuthContext";
import { seedStudentAuth } from "../testUtils";

function renderStudentLayout() {
  seedStudentAuth({ id: 1, full_name: "Иван Иванов" });

  return render(
    <MemoryRouter initialEntries={["/"]}>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<div data-testid="page-content">Страница</div>} />
          </Route>
          <Route path="/login" element={<div>Login</div>} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>
  );
}

describe("Layout (интеграционный)", () => {
  it("открывает мобильное меню по клику на бургер", async () => {
    const user = userEvent.setup();
    renderStudentLayout();

    expect(screen.queryByText("Иван Иванов")).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: "Выйти" })).toHaveLength(1);

    await user.click(screen.getByRole("button", { name: "Открыть меню" }));

    expect(screen.getByRole("button", { name: "Открыть меню" })).toHaveAttribute(
      "aria-expanded",
      "true"
    );
    expect(screen.getAllByRole("button", { name: "Выйти" })).toHaveLength(2);
    expect(screen.getByTestId("page-content")).toBeInTheDocument();
  });

  it("выходит из аккаунта и переходит на /login", async () => {
    const user = userEvent.setup();
    renderStudentLayout();

    await user.click(screen.getByRole("button", { name: "Открыть меню" }));
    const logoutButtons = screen.getAllByRole("button", { name: "Выйти" });
    await user.click(logoutButtons[logoutButtons.length - 1]);

    expect(screen.getByText("Login")).toBeInTheDocument();
    expect(localStorage.getItem("algoritmika_token")).toBeNull();
  });
});
