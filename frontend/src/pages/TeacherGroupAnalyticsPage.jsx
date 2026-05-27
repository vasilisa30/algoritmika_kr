import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { fetchTeacherGroupAnalytics } from "../api/client";
import { useAuth } from "../context/AuthContext";

function Bar({ value }) {
  const safe = Math.max(0, Math.min(100, Number(value) || 0));
  return (
    <div className="analytics-bar">
      <div className="analytics-bar__fill" style={{ width: `${safe}%` }} />
      <span className="analytics-bar__label">{safe}%</span>
    </div>
  );
}

export default function TeacherGroupAnalyticsPage() {
  const { groupName } = useParams();
  const decodedName = decodeURIComponent(groupName);
  const { token } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const result = await fetchTeacherGroupAnalytics(token, decodedName);
        setData(result);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token, decodedName]);

  if (loading) return <p className="loading">Загрузка аналитики...</p>;
  if (error) return <p className="error-box">{error}</p>;
  if (!data) return null;

  return (
    <>
      <Link
        to={`/teacher/groups/${encodeURIComponent(decodedName)}`}
        className="back-link"
      >
        ← К группе {decodedName}
      </Link>
      <section className="card page-section">
        <h2 className="page-title">Аналитика группы {decodedName}</h2>
      </section>

      <section className="grid-2 page-section">
        <article className="card">
          <h3>Посещаемость</h3>
          <p className="muted">
            Присутствий: {data.attendance.present_count} из{" "}
            {data.attendance.total_classes}
          </p>
          <Bar value={data.attendance.percent} />
        </article>
        <article className="card">
          <h3>Выполнение ДЗ</h3>
          <p className="muted">
            Выполнено: {data.homework.done_assignments} из{" "}
            {data.homework.total_assignments}
          </p>
          <Bar value={data.homework.percent} />
        </article>
      </section>

      <section className="card">
        <h3>Отстающие ученики</h3>
        {data.lagging_students.length === 0 ? (
          <p className="empty-state">Пока нет данных</p>
        ) : (
          <ul className="schedule-list">
            {data.lagging_students.map((item) => (
              <li key={item.id} className="schedule-item">
                <strong>
                  <Link to={`/teacher/students/${item.id}`} className="entity-link">
                    {item.full_name}
                  </Link>
                </strong>
                <p className="course-meta">
                  <span>Прогресс ДЗ: {Math.round(item.progress_percent)}%</span>
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}

