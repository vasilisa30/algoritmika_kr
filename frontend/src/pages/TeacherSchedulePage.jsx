import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { fetchTeacherSchedule } from "../api/client";
import { useAuth } from "../context/AuthContext";

function formatDate(value) {
  if (!value) return "—";
  return new Date(value).toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export default function TeacherSchedulePage() {
  const { token } = useAuth();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchTeacherSchedule(token);
        setItems(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token]);

  const grouped = useMemo(() => {
    const map = new Map();
    items.forEach((item) => {
      const key = item.group_name;
      const bucket = map.get(key) || [];
      bucket.push(item);
      map.set(key, bucket);
    });
    return Array.from(map.entries());
  }, [items]);

  if (loading) return <p className="loading">Загрузка расписания...</p>;
  if (error) return <p className="error-box">{error}</p>;

  return (
    <>
      <Link to="/teacher" className="back-link">
        ← К группам
      </Link>
      <section className="card page-section">
        <h2 className="page-title">Расписание преподавателя</h2>
        <p className="muted">Все занятия по всем вашим группам</p>
      </section>
      <section className="card">
        {grouped.length === 0 ? (
          <p className="empty-state">У вас пока нет занятий в расписании</p>
        ) : (
          <div className="assignments-list">
            {grouped.map(([groupName, rows]) => (
              <article key={groupName} className="assignment-card">
                <div className="assignment-card__head">
                  <h4 className="assignment-card__title">
                    <Link
                      to={`/teacher/groups/${encodeURIComponent(groupName)}`}
                      className="entity-link"
                    >
                      {groupName}
                    </Link>
                  </h4>
                </div>
                <ul className="schedule-list">
                  {rows.map((row) => (
                    <li key={row.id_class} className="schedule-item">
                      <strong>
                        {formatDate(row.class_date)}
                        {row.class_time ? `, ${row.class_time}` : ""}
                      </strong>
                      <span>{row.lesson_title}</span>
                      <p className="course-meta">
                        <span>{row.course_title}</span>
                        <span>{row.location}</span>
                        <span>{row.class_status}</span>
                      </p>
                    </li>
                  ))}
                </ul>
              </article>
            ))}
          </div>
        )}
      </section>
    </>
  );
}

