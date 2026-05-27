import { statusClass } from "../utils/status";

function isNewTeacherComment(assignment) {
  if (!assignment?.comment) return false;
  const updated = assignment.comment_updated_at ? new Date(assignment.comment_updated_at).getTime() : null;
  const viewed = assignment.comment_viewed_by_student_at ? new Date(assignment.comment_viewed_by_student_at).getTime() : null;
  if (!updated) return true; // комментарий есть, но меток нет — считаем новым
  if (!viewed) return true;
  return viewed < updated;
}

export default function AssignmentCard({
  assignment,
  children,
  showStatus = true,
  showTeacherComment = true,
}) {
  return (
    <article className="assignment-card">
      <div className="assignment-card__head">
        <h4 className="assignment-card__title">{assignment.title}</h4>
        {showStatus ? (
          <span className={`status-pill ${statusClass(assignment.status)}`}>
            {assignment.status || "Не сдано"}
          </span>
        ) : null}
      </div>

      {showTeacherComment && assignment.comment && isNewTeacherComment(assignment) ? (
        <p className="muted assignment-card__meta">Новый комментарий преподавателя</p>
      ) : null}

      {assignment.description ? (
        <div className="assignment-card__task">
          <p className="assignment-card__task-text">{assignment.description}</p>
        </div>
      ) : null}

      {showTeacherComment && assignment.comment ? (
        <div className="assignment-card__feedback">
          <p className="assignment-card__feedback-label muted">Комментарий преподавателя</p>
          <p className="assignment-card__feedback-text">{assignment.comment}</p>
        </div>
      ) : null}

      {children ? <div className="assignment-card__answer">{children}</div> : null}
    </article>
  );
}
