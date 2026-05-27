import { MemoryRouter } from "react-router-dom";
import { render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import DashboardPage from "../../pages/DashboardPage";
import { AuthProvider } from "../../context/AuthContext";
import * as api from "../../api/client";
import { seedStudentAuth } from "../testUtils";

vi.mock("../../api/client");

function renderDashboard() {
  seedStudentAuth({ id: 1, full_name: "Ivan Ivanov" });

  return render(
    <MemoryRouter>
      <AuthProvider>
        <DashboardPage />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe("DashboardPage (интеграционный)", () => {
  beforeEach(() => {
    vi.mocked(api.fetchCourses).mockResolvedValue([
      {
        id: 1,
        title: "Python Start",
        next_class_date: "2026-05-20",
        next_class_time: "18:00",
        location: "Main st, room 101",
        progress_percent: 55,
      },
    ]);
    vi.mocked(api.fetchSchedule).mockResolvedValue([
      {
        course_id: 1,
        course_title: "Python Start",
        lesson_title: "Variables",
        class_date: "2026-05-20",
        class_time: "18:00",
        location: "Main st, room 101",
      },
    ]);
  });

  it("renders courses and schedule from API", async () => {
    renderDashboard();

    await waitFor(() => {
      expect(screen.getAllByText("Python Start").length).toBeGreaterThan(0);
    });

    expect(screen.getByText("Variables")).toBeInTheDocument();
    expect(screen.getByText("55%")).toBeInTheDocument();
  });
});
