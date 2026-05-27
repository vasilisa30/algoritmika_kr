export default function AdminTable({
  columns,
  rows,
  loading,
  emptyText = "Нет записей",
  onRowClick,
  rowKey = "id",
}) {
  if (loading) {
    return <p className="loading">Загрузка...</p>;
  }

  if (!rows.length) {
    return <p className="empty-state">{emptyText}</p>;
  }

  return (
    <div className="admin-table-wrap">
      <table className="admin-table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col.key}>{col.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={row[rowKey] ?? row.name}
              className={onRowClick ? "admin-table-row-clickable" : ""}
              onClick={onRowClick ? () => onRowClick(row) : undefined}
            >
              {columns.map((col) => (
                <td key={col.key}>
                  {col.render ? col.render(row) : row[col.key] ?? "—"}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
