function fileLabel(submission) {
  if (!submission?.files && !submission?.file_url) return null;
  const path = submission.files || submission.file_url || "";
  const parts = path.split("/");
  return parts[parts.length - 1] || "Прикреплённый файл";
}

export default function AssignmentSubmissionView({ submission, readOnly = false }) {
  if (!submission?.text && !submission?.file_url) {
    return (
      <p className="muted submission-view__empty">
        {readOnly ? "Ученик ещё не отправил ответ" : "Ответ не отправлен"}
      </p>
    );
  }

  const savedAt = submission?.saved_at ? new Date(submission.saved_at) : null;
  const viewedAt = submission?.viewed_by_teacher_at
    ? new Date(submission.viewed_by_teacher_at)
    : null;

  return (
    <div className="submission-view">
      {readOnly ? <p className="form-field__label muted">Ответ ученика</p> : null}
      <p className="muted submission-view__meta">
        {savedAt ? `Отправлено: ${savedAt.toLocaleString("ru-RU")}` : "Отправлено"}
        {viewedAt ? ` · просмотрено: ${viewedAt.toLocaleString("ru-RU")}` : " · не просмотрено"}
      </p>
      {submission.text ? <p className="submission-view__text">{submission.text}</p> : null}
      {submission.file_url ? (
        <p className="submission-view__file">
          <a href={submission.file_url} target="_blank" rel="noreferrer" className="entity-link">
            {fileLabel(submission)}
          </a>
        </p>
      ) : null}
    </div>
  );
}
