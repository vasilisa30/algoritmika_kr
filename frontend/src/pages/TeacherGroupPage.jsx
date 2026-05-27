import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { fetchGroupStudents } from "../api/client";
import { useAuth } from "../context/AuthContext";
import ProgressBar from "../components/ProgressBar";

function formatDate(dateStr) {
  if (!dateStr) return "—";
  return new Date(dateStr).toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export default function TeacherGroupPage() {
  const { groupName } = useParams();
  const decodedName = decodeURIComponent(groupName);
  const { token } = useAuth();
  const [students, setStudents] = useState([]);
  const [groupMeta, setGroupMeta] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchGroupStudents(token, decodedName);
        setStudents(data.students);
        setGroupMeta({
          courseId: data.course_id,
          courseTitle: data.course_title,
        });
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token, decodedName]);

  if (loading) {
    return <p className="loading">Загрузка списка учеников...</p>;
  }

  if (error) {
    return <p className="error-box">{error}</p>;
  }

  return (
    <>
      <Link to="/teacher" className="back-link">
        ← К группам
      </Link>

      <section className="card page-section">
        <h2 className="page-title">{decodedName}</h2>
        {groupMeta?.courseId ? (
          <p className="muted">
            Курс:{" "}
            <Link to={`/teacher/courses/${groupMeta.courseId}`} className="entity-link">
              {groupMeta.courseTitle}
            </Link>
          </p>
        ) : (
          <p className="muted">Список учеников группы</p>
        )}
        <p style={{ marginTop: 14 }}>
          <Link
            to={`/teacher/groups/${encodeURIComponent(decodedName)}/attendance`}
            className="btn btn-primary"
          >
            Отметить посещаемость
          </Link>
          {" "}
          <Link
            to={`/teacher/groups/${encodeURIComponent(decodedName)}/analytics`}
            className="btn btn-ghost"
          >
            Аналитика группы
          </Link>
        </p>
      </section>

      <section className="card">
        {students.length === 0 ? (
          <p className="empty-state">В группе пока нет учеников</p>
        ) : (
          <ul className="student-list">
            {students.map((student) => (
              <li key={student.id}>
                <Link
                  to={`/teacher/students/${student.id}`}
                  className="student-list-item"
                >
                  <div>
                    <strong>{student.full_name}</strong>
                    <p className="course-meta" style={{ marginTop: 4 }}>
                      <span>Тел.: {student.phone || "не указан"}</span>
                      <span>Зачислен: {formatDate(student.enrollment_date)}</span>
                    </p>
                  </div>
                  <ProgressBar value={student.progress_percent} />
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}
