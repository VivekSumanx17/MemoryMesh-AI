

export function Heading({ title, subtitle }) {
  return (
    <div className="page-heading">
      <h1>{title}</h1>
      <p>{subtitle}</p>
    </div>
  );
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
