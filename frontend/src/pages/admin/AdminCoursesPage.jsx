import { Link, useNavigate } from "react-router-dom";
import AdminListToolbar from "../../components/admin/AdminListToolbar";
import AdminPagination from "../../components/admin/AdminPagination";
import AdminTable from "../../components/admin/AdminTable";
import { useAdminList } from "../../hooks/useAdminList";

export default function AdminCoursesPage() {
  const navigate = useNavigate();
  const list = useAdminList("courses");

  const columns = [
    { key: "id", label: "ID" },
    { key: "title", label: "Название" },
    { key: "course_status", label: "Статус" },
    { key: "age_group", label: "Возраст" },
    { key: "difficulty", label: "Сложность" },
  ];

  return (
    <section className="card">
      <h2>Курсы</h2>
      <AdminListToolbar
        search={list.search}
        onSearchChange={list.setSearch}
        onSubmit={list.submitSearch}
        createLabel="+ Добавить"
        createTo="/admin/courses/new"
        CreateLink={Link}
      />
      {list.error ? <p className="error-box">{list.error}</p> : null}
      <AdminTable
        columns={columns}
        rows={list.rows}
        loading={list.loading}
        onRowClick={(row) => navigate(`/admin/courses/${row.id}`)}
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
