import { useEffect, useState } from "react";
import api from "../api/client";
import {
  Heading, MemoryTable, Feedback,
  useRequest, asList
} from "../components/UI";

export default function Memories() {
  const req = useRequest();
  const [status, setStatus] = useState("all");
  const [query, setQuery] = useState("");

  function load() {
    req.run(() => api.get("/memories"));
  }

  useEffect(() => { load(); }, []);

  const records = asList(req.data).filter(m =>
    (status === "all" || m.status === status) &&
    `${m.entity} ${m.attribute} ${m.value}`
      .toLowerCase().includes(query.toLowerCase())
  );

  return (
    <>
      <Heading
        title="Memory Explorer"
        subtitle="Inspect stored knowledge and its confidence."
      />

      <section className="panel">
        <div className="toolbar">
          <input placeholder="Filter memories..."
            value={query} onChange={e => setQuery(e.target.value)} />

          <select value={status}
            onChange={e => setStatus(e.target.value)}>
            {["all","active","historical","pending",
              "disputed","quarantined","rejected"].map(s => (
              <option key={s}>{s}</option>
            ))}
          </select>

          <button onClick={load}>Refresh</button>
        </div>

        <Feedback request={req} />
        <p>{records.length} memories</p>
        <MemoryTable memories={records} />
      </section>
    </>
  );
}
