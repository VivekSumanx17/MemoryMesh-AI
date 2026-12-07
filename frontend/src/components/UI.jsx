import { useState } from "react";

export function Heading({ title, subtitle }) {
  return (
    <div className="page-heading">
      <h1>{title}</h1>
      <p>{subtitle}</p>
    </div>
  );
}

export function useRequest() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);

  async function run(request) {
    setLoading(true);
    setError("");

    try {
      const response = await request();
      setData(response.data);
      return response.data;
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(
        typeof detail === "string"
          ? detail
          : detail
          ? JSON.stringify(detail)
          : err.message
      );
      return null;
    } finally {
      setLoading(false);
    }
  }

  return { loading, error, data, run };
}

export function Feedback({ request }) {
  return (
    <>
      {request.loading && (
        <div className="notice">Processing request...</div>
      )}
      {request.error && (
        <div className="error">{request.error}</div>
      )}
    </>
  );
}

export function asList(data) {
  if (Array.isArray(data)) return data;

  for (const key of [
    "memories", "results", "sources", "conflicts",
    "logs", "items", "entities", "decisions",
    "quarantined", "records"
  ]) {
    if (Array.isArray(data?.[key])) return data[key];
  }

  return [];
}

export function Status({ value }) {
  return (
    <span className={`pill ${value || "unknown"}`}>
      {value || "Unknown"}
    </span>
  );
}

export function MemoryTable({ memories = [] }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Entity</th>
            <th>Attribute</th>
            <th>Value</th>
            <th>Status</th>
            <th>Confidence</th>
          </tr>
        </thead>
        <tbody>
          {memories.map((m, i) => (
            <tr key={m.id ?? m.memory_id ?? i}>
              <td>#{m.id ?? m.memory_id}</td>
              <td>{m.entity}</td>
              <td>{m.attribute}</td>
              <td>{m.value}</td>
              <td><Status value={m.status} /></td>
              <td>
                {m.confidence == null
                  ? "—"
                  : `${(m.confidence * 100).toFixed(1)}%`}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!memories.length && (
        <p className="empty">No memory records found.</p>
      )}
    </div>
  );
}

export function Result({ data }) {
  if (data == null) return null;

  return (
    <pre className="result">
      {JSON.stringify(data, null, 2)}
    </pre>
  );
}
