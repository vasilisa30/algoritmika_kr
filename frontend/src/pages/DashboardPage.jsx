import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchCourses, fetchSchedule } from "../api/client";
import { useAuth } from "../context/AuthContext";
import ProgressBar from "../components/ProgressBar";

function formatDate(dateStr, timeStr) {
  if (!dateStr) return "Дата уточняется";
  const date = new Date(dateStr);
  const formatted = date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
  });
  return timeStr ? `${formatted}, ${timeStr}` : formatted;
}

export default function DashboardPage() {
  const { token, student } = useAuth();
  const [courses, setCourses] = useState([]);
  const [schedule, setSchedule] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const [coursesData, scheduleData] = await Promise.all([
          fetchCourses(token),
          fetchSchedule(token),
        ]);
        setCourses(coursesData);
        setSchedule(scheduleData);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token]);

  if (loading) {
    return <p className="loading">Загрузка кабинета...</p>;
  }

  if (error) {
    return <p className="error-box">{error}</p>;
  }

  return (
    <>
      <section className="card" style={{ marginBottom: 20 }}>
        <h2>Здравствуйте, {student?.full_name}</h2>
        <p className="muted">Здесь ваши курсы и ближайшие занятия</p>
      </section>

      <section className="grid-2">
        <section className="card">
          <h2>Мои курсы</h2>
          {courses.length === 0 ? (
            <p className="empty-state">Пока нет активных курсов</p>
          ) : (
            <section className="course-list">
              {courses.map((course) => (
                <Link key={course.id} to={`/courses/${course.id}`} className="course-card">
                  <h3>{course.title}</h3>
                  <p className="course-meta">
                    <span>Ближайшее: {formatDate(course.next_class_date, course.next_class_time)}</span>
                    <span>{course.location}</span>
                  </p>
                  <ProgressBar value={course.progress_percent} />
                </Link>
              ))}
            </section>
          )}
        </section>

        <section className="card">
          <h2>Расписание</h2>
          {schedule.length === 0 ? (
            <p className="empty-state">Нет предстоящих занятий</p>
          ) : (
            <ul className="schedule-list">
              {schedule.map((item, index) => (
                <li key={`${item.course_id}-${item.class_date}-${index}`} className="schedule-item">
                  <strong>{item.course_title}</strong>
                  <span>{item.lesson_title}</span>
                  <p className="course-meta" style={{ marginTop: 6 }}>
                    <span>{formatDate(item.class_date, item.class_time)}</span>
                    <span>{item.location}</span>
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>
      </section>
    </>
  );
}
