export default function AdminListToolbar({
  search,
  onSearchChange,
  onSubmit,
  createLabel,
  createTo,
  CreateLink,
}) {
  return (
    <div className="admin-toolbar">
      <form
        className="admin-search-form"
        onSubmit={(e) => {
          e.preventDefault();
          onSubmit();
        }}
      >
        <input
          type="search"
          placeholder="Поиск..."
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
        />
        <button type="submit" className="btn btn-ghost">
          Найти
        </button>
      </form>
      {createLabel && CreateLink ? (
        <CreateLink to={createTo} className="btn btn-primary">
          {createLabel}
        </CreateLink>
      ) : null}
    </div>
  );
}
