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
  birth_date: "",
  gender: "",
  admission_date: "",
  phone: "",
};

export default function AdminStudentFormPage() {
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
        const data = await fetchAdminItem(token, "students", id);
        setForm({
          username: data.username || "",
          password: data.password || "",
          first_name: data.first_name || "",
          last_name: data.last_name || "",
          middle_name: data.middle_name || "",
          birth_date: data.birth_date || "",
          gender: data.gender || "",
          admission_date: data.admission_date || "",
          phone: data.phone || "",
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
      if (isNew) {
        await createAdminItem(token, "students", form);
      } else {
        await updateAdminItem(token, "students", id, form);
      }
      navigate("/admin/students");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Удалить ученика?")) return;
    try {
      await deleteAdminItem(token, "students", id);
      navigate("/admin/students");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <p className="loading">Загрузка...</p>;

  return (
    <>
      <Link to="/admin/students" className="back-link">
        ← К списку
      </Link>
      <section className="card">
        <h2>{isNew ? "Новый ученик" : `Ученик #${id}`}</h2>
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
            Дата рождения
            <input type="date" value={form.birth_date} onChange={(e) => setField("birth_date", e.target.value)} required />
          </label>
          <label className="form-field">
            Пол (М/Ж)
            <input value={form.gender} onChange={(e) => setField("gender", e.target.value)} maxLength={1} />
          </label>
          <label className="form-field">
            Дата поступления
            <input type="date" value={form.admission_date} onChange={(e) => setField("admission_date", e.target.value)} required />
          </label>
          <label className="form-field">
            Телефон
            <input value={form.phone} onChange={(e) => setField("phone", e.target.value)} />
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
