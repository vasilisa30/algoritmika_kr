import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { fetchStudentDetail, updateAssignmentStatus } from "../api/client";
import { useAuth } from "../context/AuthContext";
import AssignmentCard from "../components/AssignmentCard";
import AssignmentCommentEditor from "../components/AssignmentCommentEditor";
import AssignmentSubmissionView from "../components/AssignmentSubmissionView";

function formatDate(dateStr, timeStr) {
  if (!dateStr) return "—";
  const date = new Date(dateStr);
  const formatted = date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
  return timeStr ? `${formatted}, ${timeStr}` : formatted;
}

function formatSimpleDate(dateStr) {
  if (!dateStr) return "—";
  return new Date(dateStr).toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export default function TeacherStudentPage() {
  const { studentId } = useParams();
  const { token } = useAuth();
  const [student, setStudent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [savingId, setSavingId] = useState(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchStudentDetail(token, studentId);
        setStudent(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token, studentId]);

  function updateAssignmentInState(assignmentId, patch) {
    setStudent((prev) => ({
      ...prev,
      assignments: prev.assignments.map((item) =>
        item.id === assignmentId ? { ...item, ...patch } : item
      ),
    }));
  }

  async function handleStatusChange(assignmentId, statusId) {
    setSavingId(assignmentId);
    try {
      const result = await updateAssignmentStatus(token, studentId, assignmentId, {
        statusId,
      });
      updateAssignmentInState(assignmentId, {
        status: result.status,
        status_id: result.status_id,
        comment: result.comment,
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setSavingId(null);
    }
  }

  async function handleCommentSave(assignment, comment) {
    setSavingId(assignment.id);
    try {
      const payload = { comment };
      if (assignment.status_id != null) {
        payload.statusId = assignment.status_id;
      }
      const result = await updateAssignmentStatus(
        token,
        studentId,
        assignment.id,
        payload
      );
      updateAssignmentInState(assignment.id, {
        status: result.status,
        status_id: result.status_id,
        comment: result.comment,
      });
    } finally {
      setSavingId(null);
    }
  }

  if (loading) {
    return <p className="loading">Загрузка профиля ученика...</p>;
  }

  if (error && !student) {
    return <p className="error-box">{error}</p>;
  }

  if (!student) {
    return null;
  }

  const backGroup = student.groups[0]?.name;
  const statuses = student.assignment_statuses || [];

  return (
    <>
      {backGroup ? (
        <Link
          to={`/teacher/groups/${encodeURIComponent(backGroup)}`}
          className="back-link"
        >
          ← К списку группы
        </Link>
      ) : (
        <Link to="/teacher" className="back-link">
          ← К группам
        </Link>
      )}

      <section className="card page-section">
        <h2 className="page-title">{student.full_name}</h2>
        <div className="info-grid">
          <p>
            <span className="muted">Телефон</span>
            <br />
            {student.phone || "не указан"}
          </p>
          <p>
            <span className="muted">Дата рождения</span>
            <br />
            {formatSimpleDate(student.birth_date)}
          </p>
          <p>
            <span className="muted">Дата поступления</span>
            <br />
            {formatSimpleDate(student.admission_date)}
          </p>
          <p>
            <span className="muted">Логин</span>
            <br />
            {student.username}
          </p>
        </div>
      </section>

      <section className="grid-2 page-section">
        <section className="card">
          <h2>Группы</h2>
          {student.groups.length === 0 ? (
            <p className="empty-state">Нет групп</p>
          ) : (
            <ul className="schedule-list">
              {student.groups.map((group) => (
                <li key={group.name} className="schedule-item">
                  <strong>
                    <Link
                      to={`/teacher/groups/${encodeURIComponent(group.name)}`}
                      className="entity-link"
                    >
                      {group.name}
                    </Link>
                  </strong>
                  <span>
                    <Link
                      to={`/teacher/courses/${group.course_id}`}
                      className="entity-link"
                    >
                      {group.course_title}
                    </Link>
                  </span>
                  <p className="course-meta">
                    <span>
                      {group.week_day}
                      {group.class_time ? `, ${group.class_time}` : ""}
                    </span>
                    <span>Зачислен: {formatSimpleDate(group.enrollment_date)}</span>
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="card">
          <h2>Посещаемость</h2>
          {student.attendance.length === 0 ? (
            <p className="empty-state">Нет записей о посещении</p>
          ) : (
            <ul className="schedule-list">
              {student.attendance.map((item, index) => (
                <li key={`${item.class_date}-${index}`} className="schedule-item">
                  <strong>{item.course_title}</strong>
                  <span>{item.lesson_title}</span>
                  <p className="course-meta">
                    <span>{formatDate(item.class_date, item.class_time)}</span>
                    <span>{item.status}</span>
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>
      </section>

      <section className="card page-section">
        <h2>Задания</h2>
        {error ? <p className="error-box">{error}</p> : null}
        {student.assignments.length === 0 ? (
          <p className="empty-state">Нет заданий по курсам ученика</p>
        ) : (
          <div className="assignments-list">
            {student.assignments.map((item) => (
              <AssignmentCard
                key={item.id}
                assignment={item}
                showTeacherComment={false}
              >
                <AssignmentSubmissionView submission={item.submission} readOnly />
                <div className="assignment-card__teacher">
                  <label className="status-editor">
                    <span className="muted">Статус</span>
                    <select
                      className="status-editor__select"
                      value={item.status_id ?? ""}
                      disabled={savingId === item.id}
                      onChange={(e) =>
                        handleStatusChange(
                          item.id,
                          e.target.value === "" ? null : Number(e.target.value)
                        )
                      }
                    >
                      <option value="">Не сдано</option>
                      {statuses.map((status) => (
                        <option key={status.id} value={status.id}>
                          {status.name}
                        </option>
                      ))}
                    </select>
                  </label>
                  <AssignmentCommentEditor
                    assignmentId={item.id}
                    initialComment={item.comment}
                    disabled={savingId === item.id}
                    onSave={(comment) => handleCommentSave(item, comment)}
                  />
                </div>
              </AssignmentCard>
            ))}
          </div>
        )}
      </section>
    </>
  );
}
