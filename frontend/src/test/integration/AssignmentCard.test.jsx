import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import AssignmentCard from "../../components/AssignmentCard";

describe("AssignmentCard (интеграционный)", () => {
  const assignment = {
    title: "Генератор паролей",
    description: "Напиши программу для паролей",
    status: "Выполнил",
    comment: "Отлично!",
  };

  it("показывает задание, статус и комментарий преподавателя", () => {
    render(<AssignmentCard assignment={assignment} />);

    expect(screen.getByRole("heading", { name: "Генератор паролей" })).toBeInTheDocument();
    expect(screen.getByText("Напиши программу для паролей")).toBeInTheDocument();
    expect(screen.getByText("Выполнил")).toBeInTheDocument();
    expect(screen.getByText("Отлично!")).toBeInTheDocument();
  });

  it("рендерит дочерние элементы в блоке ответа", () => {
    render(
      <AssignmentCard assignment={assignment} showTeacherComment={false}>
        <textarea aria-label="Ответ" />
      </AssignmentCard>
    );

    expect(screen.getByLabelText("Ответ")).toBeInTheDocument();
    expect(screen.queryByText("Отлично!")).not.toBeInTheDocument();
  });
});
