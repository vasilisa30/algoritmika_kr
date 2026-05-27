import { Link } from "react-router-dom";

const SECTIONS = [
  { to: "/admin/students", title: "Ученики", text: "Логины, пароли, ФИО, контакты" },
  { to: "/admin/teachers", title: "Преподаватели", text: "Сотрудники и учётные данные" },
  { to: "/admin/courses", title: "Курсы", text: "Программы и статусы" },
  { to: "/admin/groups", title: "Группы", text: "Расписание, преподаватели, филиалы" },
  { to: "/admin/enrollments", title: "Зачисления", text: "Связь учеников с группами" },
];

export default function AdminDashboardPage() {
  return (
    <>
      <section className="card" style={{ marginBottom: 20 }}>
        <h2>Управление платформой</h2>
        <p className="muted">Полный доступ к данным: создание, редактирование, удаление</p>
      </section>
      <section className="admin-dashboard-grid">
        {SECTIONS.map((item) => (
          <Link key={item.to} to={item.to} className="course-card">
            <h3>{item.title}</h3>
            <p className="muted" style={{ margin: 0 }}>
              {item.text}
            </p>
          </Link>
        ))}
      </section>
    </>
  );
}
