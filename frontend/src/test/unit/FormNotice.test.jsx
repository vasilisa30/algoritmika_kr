import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import FormNotice from "../../components/FormNotice";

describe("FormNotice (модульный)", () => {
  it("не рендерится без сообщения", () => {
    const { container } = render(<FormNotice message="" />);
    expect(container).toBeEmptyDOMElement();
  });

  it("показывает успешное уведомление", () => {
    render(<FormNotice message="Текст сохранён" type="success" />);
    const notice = screen.getByRole("status");
    expect(notice).toHaveTextContent("Текст сохранён");
    expect(notice).toHaveClass("form-notice--success");
  });

  it("показывает ошибку с role=alert", () => {
    render(<FormNotice message="Ошибка" type="error" />);
    expect(screen.getByRole("alert")).toHaveTextContent("Ошибка");
  });
});
