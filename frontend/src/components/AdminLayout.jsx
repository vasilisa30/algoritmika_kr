import { useState } from "react";
import { Link, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const NAV = [
  { to: "/admin", label: "Обзор", end: true },
  { to: "/admin/students", label: "Ученики" },
  { to: "/admin/teachers", label: "Преподаватели" },
  { to: "/admin/courses", label: "Курсы" },
  { to: "/admin/groups", label: "Группы" },
  { to: "/admin/enrollments", label: "Зачисления" },
];

export default function AdminLayout() {
  const { admin, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="app-shell admin-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">А</span>
          <div>
            <h1>Алгоритмика</h1>
            <p>Панель администратора</p>
          </div>
        </div>
        <div className="topbar-actions">
          <div className="topbar-actions__desktop">
            <span className="muted">
              {admin?.full_name}
              {admin?.position_title ? ` · ${admin.position_title}` : ""}
            </span>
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

      <nav className="admin-nav">
        {NAV.map((item) => (
          <Link
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) => `admin-nav-link ${isActive ? "active" : ""}`}
          >
            {item.label}
          </Link>
        ))}
      </nav>

      {mobileOpen ? (
        <div className="mobile-menu">
          <nav className="mobile-menu__nav">
            {NAV.map((item) => (
              <Link
                key={item.to}
                to={item.to}
                end={item.end}
                className="mobile-menu__link"
                onClick={() => setMobileOpen(false)}
              >
                {item.label}
              </Link>
            ))}
          </nav>
          <button
            type="button"
            className="btn btn-ghost mobile-menu__logout"
            onClick={handleLogout}
          >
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
