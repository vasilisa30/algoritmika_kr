import { useCallback, useEffect, useRef, useState } from "react";

export function useSaveFeedback(resetMs = 3000) {
  const [state, setState] = useState("idle");
  const [notice, setNotice] = useState("");
  const timerRef = useRef(null);

  useEffect(() => () => clearTimeout(timerRef.current), []);

  const reset = useCallback(() => {
    clearTimeout(timerRef.current);
    setState("idle");
    setNotice("");
  }, []);

  const run = useCallback(
    async (fn, { successMessage = "Сохранено" } = {}) => {
      clearTimeout(timerRef.current);
      setState("saving");
      setNotice("");
      try {
        const result = await fn();
        setState("saved");
        setNotice(successMessage);
        if (resetMs != null && Number(resetMs) > 0) {
          timerRef.current = setTimeout(reset, resetMs);
        }
        return result;
      } catch (err) {
        setState("error");
        setNotice(err.message || "Не удалось сохранить");
        throw err;
      }
    },
    [reset, resetMs]
  );

  return {
    state,
    notice,
    run,
    reset,
    isSaving: state === "saving",
    isSaved: state === "saved",
  };
}
