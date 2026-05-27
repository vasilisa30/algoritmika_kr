import { useState } from "react";
import { Link } from "react-router-dom";
import AdminListToolbar from "../../components/admin/AdminListToolbar";
import AdminPagination from "../../components/admin/AdminPagination";
import AdminTable from "../../components/admin/AdminTable";
import { createAdminItem, deleteAdminItem } from "../../api/client";
import { useAuth } from "../../context/AuthContext";
import { useAdminList } from "../../hooks/useAdminList";

export default function AdminEnrollmentsPage() {
  const { token } = useAuth();
  const list = useAdminList("enrollments");
  const [form, setForm] = useState({ id_student: "", id_group_name: "", enrollment_date: "" });
  const [saving, setSaving] = useState(false);

  const columns = [
    { key: "id", label: "ID" },
    {
      key: "student_name",
      label: "Ученик",
      render: (row) => (
        <Link to={`/admin/students/${row.student_id}`} className="admin-inline-link">
          {row.student_name}
        </Link>
      ),
    },
    { key: "student_username", label: "Логин" },
    {
      key: "group_name",
      label: "Группа",
      render: (row) => (
        <Link
          to={`/admin/groups/${encodeURIComponent(row.group_name)}`}
          className="admin-inline-link"
        >
          {row.group_name}
        </Link>
      ),
    },
    { key: "course_title", label: "Курс" },
    { key: "enrollment_date", label: "Дата" },
    {
      key: "actions",
      label: "",
      render: (row) => (
        <button
          type="button"
          className="btn btn-ghost"
          style={{ padding: "6px 10px" }}
          onClick={async (e) => {
            e.stopPropagation();
            if (!window.confirm("Удалить зачисление?")) return;
            try {
              await deleteAdminItem(token, "enrollments", row.id);
              list.reload();
            } catch (err) {
              alert(err.message);
            }
          }}
        >
          Удалить
        </button>
      ),
    },
  ];

  const handleCreate = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await createAdminItem(token, "enrollments", {
        id_student: Number(form.id_student),
        id_group_name: form.id_group_name,
        enrollment_date: form.enrollment_date || undefined,
      });
      setForm({ id_student: "", id_group_name: "", enrollment_date: "" });
      list.reload();
    } catch (err) {
      alert(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <section className="card" style={{ marginBottom: 20 }}>
        <h2>Новое зачисление</h2>
        <form className="admin-form admin-form-inline" onSubmit={handleCreate}>
          <label className="form-field">
            ID ученика
            <input
              type="number"
              value={form.id_student}
              onChange={(e) => setForm((p) => ({ ...p, id_student: e.target.value }))}
              required
            />
          </label>
          <label className="form-field">
            Название группы
            <input
              value={form.id_group_name}
              onChange={(e) => setForm((p) => ({ ...p, id_group_name: e.target.value }))}
              required
            />
          </label>
          <label className="form-field">
            Дата
            <input
              type="date"
              value={form.enrollment_date}
              onChange={(e) => setForm((p) => ({ ...p, enrollment_date: e.target.value }))}
            />
          </label>
          <button type="submit" className="btn btn-primary" disabled={saving}>
            {saving ? "..." : "Добавить"}
          </button>
        </form>
      </section>

      <section className="card">
        <h2>Зачисления</h2>
        <AdminListToolbar
          search={list.search}
          onSearchChange={list.setSearch}
          onSubmit={list.submitSearch}
        />
        {list.error ? <p className="error-box">{list.error}</p> : null}
        <AdminTable columns={columns} rows={list.rows} loading={list.loading} />
        <AdminPagination
          page={list.page}
          pageSize={list.pageSize}
          count={list.count}
          onPageChange={list.setPage}
        />
      </section>
    </>
  );
}
