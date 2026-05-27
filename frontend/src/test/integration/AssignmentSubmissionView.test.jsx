import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import AssignmentSubmissionView from "../../components/AssignmentSubmissionView";

describe("AssignmentSubmissionView (интеграционный)", () => {
  it("показывает заглушку, если ответа нет", () => {
    render(<AssignmentSubmissionView submission={null} readOnly />);
    expect(screen.getByText("Ученик ещё не отправил ответ")).toBeInTheDocument();
  });

  it("отображает текст и ссылку на файл", () => {
    render(
      <AssignmentSubmissionView
        readOnly
        submission={{
          text: "Мой ответ",
          file_url: "/media/student_41_assignment_421_file.docx",
          files: "uploads/student_41_assignment_421_file.docx",
        }}
      />
    );

    expect(screen.getByText("Ответ ученика")).toBeInTheDocument();
    expect(screen.getByText("Мой ответ")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "student_41_assignment_421_file.docx" })).toHaveAttribute(
      "href",
      "/media/student_41_assignment_421_file.docx"
    );
  });
});
