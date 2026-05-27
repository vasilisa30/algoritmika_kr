import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import AssignmentSubmissionEditor from "../../components/AssignmentSubmissionEditor";
import * as api from "../../api/client";

vi.mock("../../api/client");

describe("AssignmentSubmissionEditor (интеграционный)", () => {
  beforeEach(() => {
    vi.mocked(api.updateAssignmentSubmission).mockResolvedValue({
      submission: { text: "Новый ответ", file_url: null },
    });
  });

  it("сохраняет текст и показывает уведомление", async () => {
    const user = userEvent.setup();
    const onSaved = vi.fn();

    render(
      <AssignmentSubmissionEditor
        assignmentId={421}
        token="student:1"
        initialSubmission={{ text: "", file_url: null }}
        onSaved={onSaved}
      />
    );

    await user.type(screen.getByLabelText("Ваш текст"), "Новый ответ");
    await user.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() => {
      expect(screen.getByText("Текст сохранён")).toBeInTheDocument();
    });

    expect(api.updateAssignmentSubmission).toHaveBeenCalledWith("student:1", 421, "Новый ответ");
    expect(onSaved).toHaveBeenCalledWith({ text: "Новый ответ", file_url: null });
    expect(screen.getByRole("button", { name: "Сохранено ✓" })).toBeInTheDocument();
  });

  it("скрывает уведомление при повторном редактировании", async () => {
    const user = userEvent.setup();

    render(
      <AssignmentSubmissionEditor
        assignmentId={421}
        token="student:1"
        initialSubmission={{ text: "Старт", file_url: null }}
      />
    );

    await user.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() => {
      expect(screen.getByText("Текст сохранён")).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText("Ваш текст"), "!");

    await waitFor(() => {
      expect(screen.queryByText("Текст сохранён")).not.toBeInTheDocument();
    });
  });

  it("показывает ошибку при неудачном сохранении", async () => {
    const user = userEvent.setup();
    vi.mocked(api.updateAssignmentSubmission).mockRejectedValue(new Error("Ошибка сервера"));

    render(
      <AssignmentSubmissionEditor
        assignmentId={421}
        token="student:1"
        initialSubmission={{ text: "fail", file_url: null }}
      />
    );

    await user.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent("Ошибка сервера");
    });
  });
});
