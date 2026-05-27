import { Link, useNavigate } from "react-router-dom";
import AdminListToolbar from "../../components/admin/AdminListToolbar";
import AdminPagination from "../../components/admin/AdminPagination";
import AdminTable from "../../components/admin/AdminTable";
import { useAdminList } from "../../hooks/useAdminList";

export default function AdminTeachersPage() {
  const navigate = useNavigate();
  const list = useAdminList("teachers");

  const columns = [
    { key: "id", label: "ID" },
    { key: "full_name", label: "ФИО" },
    { key: "username", label: "Логин" },
    { key: "password", label: "Пароль" },
    { key: "email", label: "Email" },
    { key: "phone", label: "Телефон" },
  ];

  return (
    <section className="card">
      <h2>Преподаватели</h2>
      <AdminListToolbar
        search={list.search}
        onSearchChange={list.setSearch}
        onSubmit={list.submitSearch}
        createLabel="+ Добавить"
        createTo="/admin/teachers/new"
        CreateLink={Link}
      />
      {list.error ? <p className="error-box">{list.error}</p> : null}
      <AdminTable
        columns={columns}
        rows={list.rows}
        loading={list.loading}
        onRowClick={(row) => navigate(`/admin/teachers/${row.id}`)}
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
