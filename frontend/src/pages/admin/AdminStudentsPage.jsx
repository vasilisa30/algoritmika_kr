import { Link, useNavigate } from "react-router-dom";
import AdminListToolbar from "../../components/admin/AdminListToolbar";
import AdminPagination from "../../components/admin/AdminPagination";
import AdminTable from "../../components/admin/AdminTable";
import { useAdminList } from "../../hooks/useAdminList";

export default function AdminStudentsPage() {
  const navigate = useNavigate();
  const list = useAdminList("students");

  const columns = [
    { key: "id", label: "ID" },
    { key: "full_name", label: "ФИО" },
    { key: "username", label: "Логин" },
    { key: "password", label: "Пароль" },
    { key: "phone", label: "Телефон" },
    { key: "admission_date", label: "Поступление" },
  ];

  return (
    <section className="card">
      <h2>Ученики</h2>
      <AdminListToolbar
        search={list.search}
        onSearchChange={list.setSearch}
        onSubmit={list.submitSearch}
        createLabel="+ Добавить"
        createTo="/admin/students/new"
        CreateLink={Link}
      />
      {list.error ? <p className="error-box">{list.error}</p> : null}
      <AdminTable
        columns={columns}
        rows={list.rows}
        loading={list.loading}
        onRowClick={(row) => navigate(`/admin/students/${row.id}`)}
      />
      <AdminPagination
        page={list.page}
        pageSize={list.pageSize}
        count={list.count}
        onPageChange={list.setPage}
      />
    </section>
  );
}
