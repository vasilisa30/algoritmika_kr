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
  id_group_name: "",
  id_course: "",
  id_service_number: "",
  week_day: "",
  class_time: "",
  frequency: "",
  max_students: "",
  id_branch_name: "",
  id_room_number: "",
  id_group_status: "",
};

export default function AdminGroupFormPage() {
  const { groupName } = useParams();
  const decodedName = groupName === "new" ? null : decodeURIComponent(groupName);
  const isNew = groupName === "new";
  const { token } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState(EMPTY);
  const [lookups, setLookups] = useState({ courses: [], teachers: [], branches: [], group_statuses: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchAdminLookups(token);
        setLookups(data);
        if (!isNew) {
          const group = await fetchAdminItem(token, "groups", decodedName);
          setForm({
            id_group_name: group.name,
            id_course: group.course_id,
            id_service_number: group.teacher_id ?? "",
            week_day: group.week_day || "",
            class_time: group.class_time || "",
            frequency: group.frequency || "",
            max_students: group.max_students ?? "",
            id_branch_name: group.branch_name || "",
            id_room_number: group.room_number || "",
            id_group_status: group.group_status_id ?? "",
          });
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token, decodedName, isNew]);

  const setField = (key, value) => setForm((prev) => ({ ...prev, [key]: value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    const payload = {
      id_group_name: form.id_group_name,
      id_course: Number(form.id_course),
      id_service_number: form.id_service_number ? Number(form.id_service_number) : null,
      week_day: form.week_day || null,
      class_time: form.class_time || null,
      frequency: form.frequency || null,
      max_students: form.max_students === "" ? null : Number(form.max_students),
      id_branch_name: form.id_branch_name || null,
      id_room_number: form.id_room_number || null,
      id_group_status: Number(form.id_group_status) || 1,
    };
    try {
      if (isNew) {
        await createAdminItem(token, "groups", payload);
      } else {
        await updateAdminItem(token, "groups", decodedName, payload);
      }
      navigate("/admin/groups");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Удалить группу?")) return;
    try {
      await deleteAdminItem(token, "groups", decodedName);
      navigate("/admin/groups");
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <p className="loading">Загрузка...</p>;

  return (
    <>
      <Link to="/admin/groups" className="back-link">
        ← К списку
      </Link>
      <section className="card">
        <h2>{isNew ? "Новая группа" : decodedName}</h2>
        {error ? <p className="error-box">{error}</p> : null}
        <form className="admin-form" onSubmit={handleSubmit}>
          <label className="form-field">
            Название группы (формат 12ABCDE34)
            <input
              value={form.id_group_name}
              onChange={(e) => setField("id_group_name", e.target.value)}
              required
              disabled={!isNew}
            />
          </label>
          <label className="form-field">
            Курс
            <select
              value={form.id_course}
              onChange={(e) => setField("id_course", e.target.value)}
              required
            >
              <option value="">Выберите</option>
              {lookups.courses?.map((c) => (
                <option key={c.id_course} value={c.id_course}>
                  {c.title}
                </option>
              ))}
            </select>
          </label>
          <label className="form-field">
            Преподаватель
            <select
              value={form.id_service_number}
              onChange={(e) => setField("id_service_number", e.target.value)}
            >
              <option value="">Не назначен</option>
              {lookups.teachers?.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.full_name}
                </option>
              ))}
            </select>
          </label>
          <label className="form-field">
            День недели
            <input value={form.week_day} onChange={(e) => setField("week_day", e.target.value)} />
          </label>
          <label className="form-field">
            Время
            <input type="time" value={form.class_time} onChange={(e) => setField("class_time", e.target.value)} />
          </label>
          <label className="form-field">
            Частота
            <input value={form.frequency} onChange={(e) => setField("frequency", e.target.value)} />
          </label>
          <label className="form-field">
            Макс. учеников
            <input
              type="number"
              value={form.max_students}
              onChange={(e) => setField("max_students", e.target.value)}
            />
          </label>
          <label className="form-field">
            Филиал
            <select
              value={form.id_branch_name}
              onChange={(e) => setField("id_branch_name", e.target.value)}
            >
              <option value="">Не указан</option>
              {lookups.branches?.map((b) => (
                <option key={b.name} value={b.name}>
                  {b.name}
                </option>
              ))}
            </select>
          </label>
          <label className="form-field">
            Аудитория
            <input value={form.id_room_number} onChange={(e) => setField("id_room_number", e.target.value)} />
          </label>
          <label className="form-field">
            Статус группы
            <select
              value={form.id_group_status}
              onChange={(e) => setField("id_group_status", e.target.value)}
              required
            >
              <option value="">Выберите</option>
              {lookups.group_statuses?.map((s) => (
                <option key={s.id_group_status} value={s.id_group_status}>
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
