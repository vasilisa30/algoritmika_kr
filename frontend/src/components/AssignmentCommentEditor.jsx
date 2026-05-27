import { useEffect, useState } from "react";
import { useSaveFeedback } from "../hooks/useSaveFeedback";
import SaveButton from "./SaveButton";
import FormNotice from "./FormNotice";

export default function AssignmentCommentEditor({
  assignmentId,
  initialComment,
  disabled,
  onSave,
}) {
  const [draft, setDraft] = useState(initialComment || "");
  const { state, notice, run, reset, isSaving } = useSaveFeedback();

  useEffect(() => {
    setDraft(initialComment || "");
    reset();
  }, [assignmentId, initialComment, reset]);

  async function handleSave() {
    try {
      await run(() => onSave(draft.trim() || null), {
        successMessage: "Комментарий сохранён",
      });
    } catch {
      /* notice shown via hook */
    }
  }

  return (
    <div className="comment-editor">
      <span className="form-field__label muted">Сообщение ученику</span>
      <textarea
        className="comment-editor__textarea"
        rows={3}
        placeholder="Комментарий к домашнему заданию..."
        value={draft}
        disabled={disabled || isSaving}
        onChange={(e) => setDraft(e.target.value)}
      />
      <div className="form-actions form-actions--compact">
        <SaveButton
          state={state}
          disabled={disabled}
          onClick={handleSave}
          labels={{
            idle: "Сохранить сообщение",
            saving: "Сохранение...",
            saved: "Сообщение сохранено ✓",
          }}
        />
        <FormNotice message={notice} type={state === "error" ? "error" : "success"} />
      </div>
    </div>
  );
}
