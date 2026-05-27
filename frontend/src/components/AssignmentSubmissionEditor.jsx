import { useEffect, useState } from "react";
import {
  submitAssignmentFile,
  updateAssignmentSubmission,
} from "../api/client";
import { useSaveFeedback } from "../hooks/useSaveFeedback";
import SaveButton from "./SaveButton";
import FormNotice from "./FormNotice";
import FileUploadButton from "./FileUploadButton";

function fileLabel(submission) {
  if (!submission?.files && !submission?.file_url) return null;
  const path = submission.files || submission.file_url || "";
  const parts = path.split("/");
  return parts[parts.length - 1] || "Файл решения";
}

export default function AssignmentSubmissionEditor({
  assignmentId,
  token,
  initialSubmission,
  onSaved,
}) {
  const [draft, setDraft] = useState(initialSubmission?.text || "");
  const [submission, setSubmission] = useState(initialSubmission);
  // Делаем так, чтобы зелёное уведомление оставалось до перезагрузки страницы
  // или до того, как пользователь начнёт редактировать текст заново.
  const textSave = useSaveFeedback(null);
  const fileSave = useSaveFeedback(null);
  const textareaId = `assignment-answer-${assignmentId}`;

  useEffect(() => {
    setDraft(initialSubmission?.text || "");
    setSubmission(initialSubmission);
  }, [assignmentId, initialSubmission?.text, initialSubmission?.file_url]);

  useEffect(() => {
    textSave.reset();
    fileSave.reset();
  }, [assignmentId]);

  async function handleSaveText() {
    try {
      const result = await textSave.run(
        () => updateAssignmentSubmission(token, assignmentId, draft.trim()),
        { successMessage: "Текст сохранён" }
      );
      setSubmission(result.submission);
      onSaved?.(result.submission);
    } catch {
      /* notice shown via textSave */
    }
  }

  async function handleFileChange(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      const result = await fileSave.run(
        () => submitAssignmentFile(token, assignmentId, file),
        { successMessage: `Файл «${file.name}» загружен` }
      );
      setSubmission(result.submission);
      onSaved?.(result.submission);
    } catch {
      /* notice shown via fileSave */
    } finally {
      event.target.value = "";
    }
  }

  const busy = textSave.isSaving || fileSave.isSaving;
  const savedText = (submission?.text || "").trim();
  const draftText = (draft || "").trim();
  const hasServerSubmission = Boolean(savedText || submission?.file_url);
  const hasUnsavedDraft = draftText !== savedText;
  const savedAt = submission?.saved_at ? new Date(submission.saved_at) : null;
  const viewedAt = submission?.viewed_by_teacher_at
    ? new Date(submission.viewed_by_teacher_at)
    : null;

  return (
    <div className="submission-editor answer-form">
      <div className="answer-form__toolbar">
        <label className="form-field__label muted" htmlFor={textareaId}>
          Ваш текст
        </label>
        <div className="answer-form__toolbar-actions">
          <SaveButton
            state={textSave.state}
            disabled={busy}
            onClick={handleSaveText}
            labels={{
              idle: "Сохранить",
              saving: "Сохранение...",
              saved: "Сохранено ✓",
            }}
          />
        </div>
      </div>

      <p className="muted submission-editor__meta">
        {!hasServerSubmission ? "Не отправлено" : hasUnsavedDraft ? "Черновик (не отправлено)" : "Отправлено"}
        {savedAt ? ` · сохранено ${savedAt.toLocaleString("ru-RU")}` : ""}
        {viewedAt ? ` · просмотрено преподавателем ${viewedAt.toLocaleString("ru-RU")}` : hasServerSubmission ? " · ещё не просмотрено преподавателем" : ""}
      </p>

      {textSave.notice ? (
        <div className="answer-form__notice">
          <FormNotice
            message={textSave.notice}
            type={textSave.state === "error" ? "error" : "success"}
          />
        </div>
      ) : null}

      <textarea
        id={textareaId}
        className="comment-editor__textarea"
        rows={4}
        placeholder="Введите ответ или пояснение к файлу..."
        value={draft}
        disabled={busy}
        onChange={(e) => {
          const next = e.target.value;
          setDraft(next);
          if (textSave.state === "saved" || textSave.state === "error") {
            textSave.reset(); // Сбросить уведомление при редактировании
          }
        }}
      />

      {submission?.file_url ? (
        <p className="submission-editor__file">
          <span className="muted">Прикреплённый файл:</span>{" "}
          <a href={submission.file_url} target="_blank" rel="noreferrer" className="entity-link">
            {fileLabel(submission)}
          </a>
        </p>
      ) : null}

      <div className="form-actions form-actions--compact">
        <FileUploadButton
          label={submission?.file_url ? "Заменить файл" : "Прикрепить файл"}
          busyLabel={fileSave.isSaving ? "Загрузка..." : undefined}
          disabled={busy}
          onChange={handleFileChange}
        />
        {fileSave.notice ? (
          <FormNotice message={fileSave.notice} type={fileSave.state === "error" ? "error" : "success"} />
        ) : null}
      </div>
    </div>
  );
}
