import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { useSaveFeedback } from "../../hooks/useSaveFeedback";

describe("useSaveFeedback (модульный)", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("показывает успех и сбрасывает состояние по таймеру", async () => {
    const { result } = renderHook(() => useSaveFeedback(3000));

    await act(async () => {
      await result.current.run(async () => ({ ok: true }), {
        successMessage: "Сохранено",
      });
    });

    expect(result.current.state).toBe("saved");
    expect(result.current.notice).toBe("Сохранено");

    act(() => {
      vi.advanceTimersByTime(3000);
    });

    expect(result.current.state).toBe("idle");
    expect(result.current.notice).toBe("");
  });

  it("не сбрасывает уведомление автоматически при resetMs = null", async () => {
    const { result } = renderHook(() => useSaveFeedback(null));

    await act(async () => {
      await result.current.run(async () => ({}), { successMessage: "Готово" });
    });

    act(() => {
      vi.advanceTimersByTime(10000);
    });

    expect(result.current.state).toBe("saved");
    expect(result.current.notice).toBe("Готово");
  });

  it("показывает ошибку при неудачном сохранении", async () => {
    const { result } = renderHook(() => useSaveFeedback(null));

    await act(async () => {
      await expect(
        result.current.run(async () => {
          throw new Error("Сеть недоступна");
        })
      ).rejects.toThrow("Сеть недоступна");
    });

    expect(result.current.state).toBe("error");
    expect(result.current.notice).toBe("Сеть недоступна");
  });

  it("reset очищает состояние вручную", async () => {
    const { result } = renderHook(() => useSaveFeedback(null));

    await act(async () => {
      await result.current.run(async () => ({}), { successMessage: "OK" });
    });

    act(() => {
      result.current.reset();
    });

    expect(result.current.state).toBe("idle");
    expect(result.current.notice).toBe("");
  });
});
