import { useState } from "react";
import { Link, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function TeacherLayout() {
  const { teacher, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">А</span>
          <div>
            <h1>Алгоритмика</h1>
            <p>Кабинет преподавателя</p>
          </div>
        </div>
        <div className="topbar-actions">
          <div className="topbar-actions__desktop">
            <Link to="/teacher" className="btn btn-ghost">
              Мои группы
            </Link>
            <Link to="/teacher/schedule" className="btn btn-ghost">
              Расписание
            </Link>
            <span className="muted">{teacher?.full_name}</span>
            <button type="button" className="btn btn-ghost" onClick={handleLogout}>
              Выйти
            </button>
          </div>

          <button
            type="button"
            className="burger-btn"
            aria-label="Открыть меню"
            aria-expanded={mobileOpen}
            onClick={() => setMobileOpen((v) => !v)}
          >
            <span className="burger-btn__lines">
              <span />
              <span />
              <span />
            </span>
          </button>
        </div>
      </header>

      {mobileOpen ? (
        <div className="mobile-menu">
          <nav className="mobile-menu__nav">
            <Link
              to="/teacher"
              className="mobile-menu__link"
              onClick={() => setMobileOpen(false)}
            >
              Мои группы
            </Link>
            <Link
              to="/teacher/schedule"
              className="mobile-menu__link"
              onClick={() => setMobileOpen(false)}
            >
              Расписание
            </Link>
          </nav>
          <button type="button" className="btn btn-ghost mobile-menu__logout" onClick={handleLogout}>
            Выйти
          </button>
        </div>
      ) : null}

      <main>
        <Outlet />
      </main>
    </div>
  );
}
