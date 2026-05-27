import { useEffect, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import {
  fetchClassAttendance,
  fetchGroupClasses,
  updateStudentAttendance,
} from "../api/client";
import { useAuth } from "../context/AuthContext";

function formatClassLabel(cls) {
  const date = new Date(cls.class_date);
  const formatted = date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
  const time = cls.class_time ? `, ${cls.class_time}` : "";
  return `${formatted}${time} — ${cls.lesson_title}`;
}

export default function TeacherAttendancePage() {
  const { groupName } = useParams();
  const decodedName = decodeURIComponent(groupName);
  const [searchParams, setSearchParams] = useSearchParams();
  const { token } = useAuth();

  const [classes, setClasses] = useState([]);
  const [sheet, setSheet] = useState(null);
  const [selectedClassId, setSelectedClassId] = useState(
    searchParams.get("class") || ""
  );
  const [loading, setLoading] = useState(true);
  const [sheetLoading, setSheetLoading] = useState(false);
  const [error, setError] = useState("");
  const [savingId, setSavingId] = useState(null);

  useEffect(() => {
    async function loadClasses() {
      try {
        const data = await fetchGroupClasses(token, decodedName);
        setClasses(data);
        if (!selectedClassId && data.length > 0) {
          setSelectedClassId(String(data[0].id));
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    loadClasses();
  }, [token, decodedName]);

  useEffect(() => {
    if (!selectedClassId) {
      setSheet(null);
      return;
    }

    async function loadSheet() {
      setSheetLoading(true);
      setError("");
      try {
        const data = await fetchClassAttendance(token, decodedName, selectedClassId);
        setSheet(data);
        setSearchParams({ class: selectedClassId }, { replace: true });
      } catch (err) {
        setError(err.message);
        setSheet(null);
      } finally {
        setSheetLoading(false);
      }
    }
    loadSheet();
  }, [token, decodedName, selectedClassId, setSearchParams]);

  async function handleStatusChange(studentId, statusId) {
    setSavingId(studentId);
    try {
      const result = await updateStudentAttendance(
        token,
        decodedName,
        selectedClassId,
        studentId,
        statusId
      );
      setSheet((prev) => ({
        ...prev,
        students: prev.students.map((student) =>
          student.id === studentId
            ? { ...student, status_id: result.status_id, status: result.status }
            : student
        ),
      }));
    } catch (err) {
      setError(err.message);
    } finally {
      setSavingId(null);
    }
  }

  if (loading) {
    return <p className="loading">Загрузка занятий...</p>;
  }

  return (
    <>
      <Link
        to={`/teacher/groups/${encodeURIComponent(decodedName)}`}
        className="back-link"
      >
        ← К группе {decodedName}
      </Link>

      <section className="card page-section">
        <h2 className="page-title">Посещаемость</h2>
        <p className="muted">Выберите занятие и отметьте статус для каждого ученика</p>

        {classes.length === 0 ? (
          <p className="empty-state">Нет запланированных занятий для этой группы</p>
        ) : (
          <label className="status-editor attendance-class-picker">
            <span className="muted">Занятие</span>
            <select
              className="status-editor__select"
              value={selectedClassId}
              onChange={(e) => setSelectedClassId(e.target.value)}
            >
              {classes.map((cls) => (
                <option key={cls.id} value={cls.id}>
                  {formatClassLabel(cls)}
                </option>
              ))}
            </select>
          </label>
        )}
      </section>

      {error ? <p className="error-box page-section">{error}</p> : null}

      {sheetLoading ? (
        <p className="loading">Загрузка списка...</p>
      ) : sheet ? (
        <section className="card page-section">
          <h2>Ученики</h2>
          {sheet.students.length === 0 ? (
            <p className="empty-state">В группе нет учеников</p>
          ) : (
            <ul className="attendance-list">
              {sheet.students.map((student) => (
                <li key={student.id} className="attendance-list__item">
                  <div className="attendance-list__student">
                    <strong>{student.full_name}</strong>
                    {student.status ? (
                      <span className="status-pill done">{student.status}</span>
                    ) : (
                      <span className="status-pill pending">Не отмечен</span>
                    )}
                  </div>
                  <label className="status-editor attendance-list__editor">
                    <span className="muted">Статус</span>
                    <select
                      className="status-editor__select"
                      value={student.status_id ?? ""}
                      disabled={savingId === student.id}
                      onChange={(e) =>
                        handleStatusChange(student.id, Number(e.target.value))
                      }
                    >
                      <option value="" disabled>
                        Выберите статус
                      </option>
                      {sheet.attendance_statuses.map((status) => (
                        <option key={status.id} value={status.id}>
                          {status.name}
                        </option>
                      ))}
                    </select>
                  </label>
                </li>
              ))}
            </ul>
          )}
        </section>
      ) : null}
    </>
  );
}
