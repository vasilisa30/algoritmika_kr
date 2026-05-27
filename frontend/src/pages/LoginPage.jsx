import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { login } from "../api/client";
import { useAuth } from "../context/AuthContext";

const ROLES = [
  { id: "student", label: "Ученик", subtitle: "Курсы и расписание" },
  { id: "teacher", label: "Преподаватель", subtitle: "Группы и ученики" },
  { id: "admin", label: "Администратор", subtitle: "Управление данными" },
];

function homeForRole(role) {
  if (role === "teacher") return "/teacher";
  if (role === "admin") return "/admin";
  return "/";
}

export default function LoginPage() {
  const { login: saveAuth, isAuthenticated, role } = useAuth();
  const navigate = useNavigate();
  const [selectedRole, setSelectedRole] = useState("student");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (isAuthenticated) {
    return <Navigate to={homeForRole(role)} replace />;
  }

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await login(username.trim(), password, selectedRole);
      saveAuth(data);
      navigate(homeForRole(selectedRole));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const activeRole = ROLES.find((r) => r.id === selectedRole);

  return (
    <section className="login-page">
      <article className="card login-card login-card-wide">
        <header className="brand" style={{ marginBottom: 20 }}>
          <span className="brand-mark">А</span>
          <section>
            <h1 style={{ margin: 0 }}>Вход в Алгоритмику</h1>
            <p className="muted" style={{ margin: "6px 0 0" }}>
              {activeRole?.subtitle}
            </p>
          </section>
        </header>

        <div className="role-tabs role-tabs-3" role="tablist" aria-label="Роль пользователя">
          {ROLES.map((item) => (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={selectedRole === item.id}
              className={`role-tab ${selectedRole === item.id ? "active" : ""}`}
              onClick={() => setSelectedRole(item.id)}
            >
              {item.label}
            </button>
          ))}
        </div>

        {error ? <p className="error-box">{error}</p> : null}
        <form onSubmit={handleSubmit}>
          <label className="form-field" htmlFor="username">
            Логин
            <input
              id="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </label>
          <label className="form-field" htmlFor="password">
            Пароль
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>
          <button className="btn btn-primary" type="submit" style={{ width: "100%" }} disabled={loading}>
            {loading ? "Вход..." : "Войти"}
          </button>
        </form>
      </article>
    </section>
  );
}
