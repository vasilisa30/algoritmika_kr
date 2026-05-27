import { useCallback, useEffect, useState } from "react";
import { fetchAdminList } from "../api/client";
import { useAuth } from "../context/AuthContext";

export function useAdminList(resource) {
  const { token } = useAuth();
  const [rows, setRows] = useState([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const pageSize = 20;

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await fetchAdminList(token, resource, { page, pageSize, search: query });
      setRows(data.results);
      setCount(data.count);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [token, resource, page, query]);

  useEffect(() => {
    load();
  }, [load]);

  const submitSearch = () => {
    setPage(1);
    setQuery(search);
  };

  return {
    rows,
    count,
    page,
    pageSize,
    search,
    setSearch,
    setPage,
    loading,
    error,
    submitSearch,
    reload: load,
  };
}
