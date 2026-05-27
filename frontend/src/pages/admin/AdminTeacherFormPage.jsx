import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  createAdminItem,
  deleteAdminItem,
  fetchAdminItem,
  updateAdminItem,
} from "../../api/client";
import { useAuth } from "../../context/AuthContext";

const EMPTY = {
  username: "",
  password: "",
  first_name: "",
  last_name: "",
  middle_name: "",
  inn: "",
  phone: "",
  email: "",
  birth_date: "",
  hire_date: "",
  termination_date: "",
  education: "",
};

export default function AdminTeacherFormPage() {
  const { id } = useParams();
  const isNew = id === "new";
  const { token } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState(EMPTY);
  const [loading, setLoading] = useState(!isNew);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (isNew) return;
    async function load() {
      try {
        const data = await fetchAdminItem(token, "teachers", id);
        setForm({
          username: data.username || "",
          password: data.password || "",
          first_name: data.first_name || "",
          last_name: data.last_name || "",
          middle_name: data.middle_name || "",
          inn: data.inn || "",
          phone: data.phone || "",
          email: data.email || "",
          birth_date: data.birth_date || "",
          hire_date: data.hire_date || "",
          termination_date: data.termination_date || "",
          education: data.education || "",
        });
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token, id, isNew]);

  const setField = (key, value) => setForm((prev) => ({ ...prev, [key]: value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      const payload = { ...form };
      if (!payload.termination_date) delete payload.termination_date;
      if (isNew) {
        await createAdminItem(token, "teachers", payload);
      } else {
        await updateAdminItem(token, "teachers", id, payload);
      }
      navigate("/admin/teachers");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Удалить преподавателя?")) return;
    try {
      await deleteAdminItem(token, "teachers", id);
      navigate("/admin/teachers");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <p className="loading">Загрузка...</p>;

  return (
    <>
      <Link to="/admin/teachers" className="back-link">
        ← К списку
      </Link>
      <section className="card">
        <h2>{isNew ? "Новый преподаватель" : `Преподаватель #${id}`}</h2>
        {error ? <p className="error-box">{error}</p> : null}
        <form className="admin-form" onSubmit={handleSubmit}>
          <label className="form-field">
            Логин
            <input value={form.username} onChange={(e) => setField("username", e.target.value)} required />
          </label>
          <label className="form-field">
            Пароль
            <input value={form.password} onChange={(e) => setField("password", e.target.value)} required={isNew} />
          </label>
          <label className="form-field">
            Фамилия
            <input value={form.last_name} onChange={(e) => setField("last_name", e.target.value)} required />
          </label>
          <label className="form-field">
            Имя
            <input value={form.first_name} onChange={(e) => setField("first_name", e.target.value)} required />
          </label>
          <label className="form-field">
            Отчество
            <input value={form.middle_name} onChange={(e) => setField("middle_name", e.target.value)} />
          </label>
          <label className="form-field">
            ИНН
            <input value={form.inn} onChange={(e) => setField("inn", e.target.value)} required />
          </label>
          <label className="form-field">
            Телефон
            <input value={form.phone} onChange={(e) => setField("phone", e.target.value)} required />
          </label>
          <label className="form-field">
            Email
            <input type="email" value={form.email} onChange={(e) => setField("email", e.target.value)} required />
          </label>
          <label className="form-field">
            Дата рождения
            <input type="date" value={form.birth_date} onChange={(e) => setField("birth_date", e.target.value)} required />
          </label>
          <label className="form-field">
            Дата приёма
            <input type="date" value={form.hire_date} onChange={(e) => setField("hire_date", e.target.value)} required />
          </label>
          <label className="form-field">
            Дата увольнения
            <input type="date" value={form.termination_date} onChange={(e) => setField("termination_date", e.target.value)} />
          </label>
          <label className="form-field">
            Образование
            <input value={form.education} onChange={(e) => setField("education", e.target.value)} />
          </label>
          <div className="admin-form-actions">
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? "Сохранение..." : "Сохранить"}
            </button>
            {!isNew ? (
              <button type="button" className="btn btn-ghost" onClick={handleDelete}>
                Удалить
              </button>
            ) : null}
          </div>
        </form>
      </section>
    </>
  );
}
