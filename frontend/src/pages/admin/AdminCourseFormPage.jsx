import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  createAdminItem,
  deleteAdminItem,
  fetchAdminItem,
  fetchAdminLookups,
  updateAdminItem,
} from "../../api/client";
import { useAuth } from "../../context/AuthContext";

const EMPTY = {
  title: "",
  description: "",
  age_group: "",
  difficulty: "",
  id_course_status: "",
};

export default function AdminCourseFormPage() {
  const { id } = useParams();
  const isNew = id === "new";
  const { token } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState(EMPTY);
  const [statuses, setStatuses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const lookups = await fetchAdminLookups(token);
        setStatuses(lookups.course_statuses || []);
        if (!isNew) {
          const data = await fetchAdminItem(token, "courses", id);
          setForm({
            title: data.title || "",
            description: data.description || "",
            age_group: data.age_group ?? "",
            difficulty: data.difficulty ?? "",
            id_course_status: data.id_course_status ?? "",
          });
        }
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
    const payload = {
      ...form,
      age_group: form.age_group === "" ? null : Number(form.age_group),
      difficulty: form.difficulty === "" ? null : Number(form.difficulty),
      id_course_status: Number(form.id_course_status),
    };
    try {
      if (isNew) {
        await createAdminItem(token, "courses", payload);
      } else {
        await updateAdminItem(token, "courses", id, payload);
      }
      navigate("/admin/courses");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Удалить курс?")) return;
    try {
      await deleteAdminItem(token, "courses", id);
      navigate("/admin/courses");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <p className="loading">Загрузка...</p>;

  return (
    <>
      <Link to="/admin/courses" className="back-link">
        ← К списку
      </Link>
      <section className="card">
        <h2>{isNew ? "Новый курс" : `Курс #${id}`}</h2>
        {error ? <p className="error-box">{error}</p> : null}
        <form className="admin-form" onSubmit={handleSubmit}>
          <label className="form-field">
            Название
            <input value={form.title} onChange={(e) => setField("title", e.target.value)} required />
          </label>
          <label className="form-field">
            Описание
            <textarea
              rows={4}
              value={form.description}
              onChange={(e) => setField("description", e.target.value)}
            />
          </label>
          <label className="form-field">
            Возрастная группа
            <input
              type="number"
              value={form.age_group}
              onChange={(e) => setField("age_group", e.target.value)}
            />
          </label>
          <label className="form-field">
            Сложность
            <input
              type="number"
              value={form.difficulty}
              onChange={(e) => setField("difficulty", e.target.value)}
            />
          </label>
          <label className="form-field">
            Статус
            <select
              value={form.id_course_status}
              onChange={(e) => setField("id_course_status", e.target.value)}
              required
            >
              <option value="">Выберите</option>
              {statuses.map((s) => (
                <option key={s.id_course_status} value={s.id_course_status}>
                  {s.status_name}
                </option>
              ))}
            </select>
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
