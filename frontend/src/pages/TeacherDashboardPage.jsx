import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchTeacherGroups } from "../api/client";
import { useAuth } from "../context/AuthContext";

function formatDate(dateStr, timeStr) {
  if (!dateStr) return "Дата уточняется";
  const date = new Date(dateStr);
  const formatted = date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
  });
  return timeStr ? `${formatted}, ${timeStr}` : formatted;
}

function formatSchedule(weekDay, classTime) {
  if (weekDay && classTime) {
    return `${weekDay}, ${classTime}`;
  }
  return weekDay || classTime || "Расписание уточняется";
}

export default function TeacherDashboardPage() {
  const { token, teacher } = useAuth();
  const [groups, setGroups] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchTeacherGroups(token);
        setGroups(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token]);

  if (loading) {
    return <p className="loading">Загрузка групп...</p>;
  }

  if (error) {
    return <p className="error-box">{error}</p>;
  }

  return (
    <>
      <section className="card" style={{ marginBottom: 20 }}>
        <h2>Здравствуйте, {teacher?.full_name}</h2>
        <p className="muted">Ваши учебные группы и списки учеников</p>
      </section>

      <section className="card">
        <h2>Мои группы</h2>
        {groups.length === 0 ? (
          <p className="empty-state">Нет назначенных групп</p>
        ) : (
          <section className="course-list">
            {groups.map((group) => (
              <article key={group.name} className="course-card group-card-split">
                <h3>
                  <Link
                    to={`/teacher/groups/${encodeURIComponent(group.name)}`}
                    className="entity-link"
                  >
                    {group.name}
                  </Link>
                </h3>
                <p style={{ margin: "0 0 8px" }}>
                  <Link
                    to={`/teacher/courses/${group.course_id}`}
                    className="entity-link entity-link-course"
                  >
                    {group.course_title}
                  </Link>
                </p>
                <p className="course-meta">
                  <span>{formatSchedule(group.week_day, group.class_time)}</span>
                  <span>{group.location}</span>
                  <span>
                    Учеников: {group.student_count}
                    {group.group_status ? ` · ${group.group_status}` : ""}
                  </span>
                </p>
                <p className="course-meta" style={{ marginTop: 6 }}>
                  <span>
                    Ближайшее: {formatDate(group.next_class_date, group.next_class_time)}
                  </span>
                </p>
              </article>
            ))}
          </section>
        )}
      </section>
    </>
  );
}
