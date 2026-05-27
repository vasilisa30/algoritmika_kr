import { Link, useNavigate } from "react-router-dom";
import AdminListToolbar from "../../components/admin/AdminListToolbar";
import AdminPagination from "../../components/admin/AdminPagination";
import AdminTable from "../../components/admin/AdminTable";
import { useAdminList } from "../../hooks/useAdminList";

export default function AdminGroupsPage() {
  const navigate = useNavigate();
  const list = useAdminList("groups");

  const columns = [
    { key: "name", label: "Группа" },
    {
      key: "course_title",
      label: "Курс",
      render: (row) => (
        <Link
          to={`/admin/courses/${row.course_id}`}
          onClick={(e) => e.stopPropagation()}
          className="admin-inline-link"
        >
          {row.course_title}
        </Link>
      ),
    },
    { key: "teacher_name", label: "Преподаватель" },
    { key: "student_count", label: "Учеников" },
    { key: "group_status", label: "Статус" },
  ];

  return (
    <section className="card">
      <h2>Группы</h2>
      <AdminListToolbar
        search={list.search}
        onSearchChange={list.setSearch}
        onSubmit={list.submitSearch}
        createLabel="+ Добавить"
        createTo="/admin/groups/new"
        CreateLink={Link}
      />
      {list.error ? <p className="error-box">{list.error}</p> : null}
      <AdminTable
        columns={columns}
        rows={list.rows}
        loading={list.loading}
        rowKey="name"
        onRowClick={(row) => navigate(`/admin/groups/${encodeURIComponent(row.name)}`)}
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
