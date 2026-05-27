import { describe, expect, it } from "vitest";
import { statusClass } from "../../utils/status";

describe("statusClass (модульный)", () => {
  it('возвращает "pending" для пустого статуса', () => {
    expect(statusClass(null)).toBe("pending");
    expect(statusClass("Не сдано")).toBe("pending");
  });

  it('возвращает "done" для сданных работ', () => {
    expect(statusClass("Сдано")).toBe("done");
    expect(statusClass("Выполнил")).toBe("done");
    expect(statusClass("Зачтено")).toBe("done");
  });

  it('возвращает "review" для статусов на проверке', () => {
    expect(statusClass("На проверке")).toBe("review");
    expect(statusClass("Ожидает")).toBe("review");
  });

  it('возвращает "warning" для прочих статусов', () => {
    expect(statusClass("Не зачтено")).toBe("warning");
  });
});
