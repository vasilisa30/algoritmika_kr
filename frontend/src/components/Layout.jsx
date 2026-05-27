import { useState } from "react";
import { Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Layout() {
  const { student, logout } = useAuth();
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
          <span className="brand-mark">{"\u0410"}</span>
          <div>
            <h1>{"\u0410\u043b\u0433\u043e\u0440\u0438\u0442\u043c\u0438\u043a\u0430"}</h1>
            <p>{"\u041b\u0438\u0447\u043d\u044b\u0439 \u043a\u0430\u0431\u0438\u043d\u0435\u0442 \u0443\u0447\u0435\u043d\u0438\u043a\u0430"}</p>
          </div>
        </div>
        <div className="topbar-actions">
          <div className="topbar-actions__desktop">
            <span className="muted">{student?.full_name}</span>
            <button type="button" className="btn btn-ghost" onClick={handleLogout}>
              {"\u0412\u044b\u0439\u0442\u0438"}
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
          <div className="mobile-menu__user muted">{student?.full_name}</div>
          <button type="button" className="btn btn-ghost mobile-menu__logout" onClick={handleLogout}>
            {"\u0412\u044b\u0439\u0442\u0438"}
          </button>
        </div>
      ) : null}

      <main>
        <Outlet />
      </main>
    </div>
  );
}