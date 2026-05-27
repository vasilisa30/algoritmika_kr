import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import SaveButton from "../../components/SaveButton";

describe("SaveButton (модульный)", () => {
  it("отображает текст для состояния idle", () => {
    render(<SaveButton state="idle" onClick={() => {}} />);
    expect(screen.getByRole("button", { name: "Сохранить" })).toBeEnabled();
  });

  it("блокирует кнопку при сохранении", () => {
    render(<SaveButton state="saving" onClick={() => {}} />);
    expect(screen.getByRole("button", { name: "Сохранение..." })).toBeDisabled();
  });

  it("показывает успешное состояние", () => {
    render(<SaveButton state="saved" onClick={() => {}} />);
    expect(screen.getByRole("button", { name: "Сохранено ✓" })).toBeInTheDocument();
  });

  it("вызывает onClick при клике", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();
    render(<SaveButton state="idle" onClick={onClick} />);

    await user.click(screen.getByRole("button", { name: "Сохранить" }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });
});
