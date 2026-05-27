import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { AuthProvider } from "../context/AuthContext";

export function seedStudentAuth(user = { id: 1, full_name: "Иван Иванов" }) {
  localStorage.setItem("algoritmika_token", "student:1");
  localStorage.setItem("algoritmika_role", "student");
  localStorage.setItem("algoritmika_user", JSON.stringify(user));
  localStorage.setItem("algoritmika_student", JSON.stringify(user));
}

export function seedTeacherAuth(user = { id: 2, full_name: "Пётр Учитель" }) {
  localStorage.setItem("algoritmika_token", "teacher:2");
  localStorage.setItem("algoritmika_role", "teacher");
  localStorage.setItem("algoritmika_user", JSON.stringify(user));
}

export function renderWithAuth(ui, { route = "/" } = {}) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <AuthProvider>{ui}</AuthProvider>
    </MemoryRouter>
  );
}
