import { useEffect, useState } from "react";
import api from "../api/client";
import { Heading, Feedback } from "../components/UI";
import { useRequest } from "../hooks/useRequest";
import { asList } from "../utils/asList";

export default function Sources() {
  const req = useRequest();
  const { run } = req;
  const save = useRequest();
  const [name, setName] = useState("");
  const [type, setType] = useState("system");
  const [reliability, setReliability] = useState(0.8);

  function load() {
    req.run(() => api.get("/sources"));
  }

  useEffect(() => {
    const timer = setTimeout(() => {
      run(() => api.get("/sources"));
    }, 0);

    return () => clearTimeout(timer);
  }, [run]);

  async function submit(e) {
    e.preventDefault();

    const result = await save.run(() =>
      api.post("/sources", {
        name,
        source_type: type,
        reliability: Number(reliability)
      })
    );

    if (result) {
      setName("");
      load();
    }
  }

  return (
    <>
      <Heading title="Knowledge Sources"
        subtitle="Manage source provenance and reliability." />

      <section className="panel">
        <h2>Add Knowledge Source</h2>

        <form onSubmit={submit} className="form-grid">
          <label>Source Name
            <input required value={name}
              onChange={e => setName(e.target.value)} />
          </label>

          <label>Source Type
            <input required value={type}
              onChange={e => setType(e.target.value)} />
          </label>

          <label>Reliability (0–1)
            <input type="number" min="0" max="1"
              step="0.05" required value={reliability}
              onChange={e => setReliability(e.target.value)} />
          </label>

          <button disabled={save.loading}>Create Source</button>
        </form>

        <Feedback request={save} />
      </section>

      <section className="panel">
        <h2>Registered Sources</h2>
        <Feedback request={req} />

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th><th>Name</th>
                <th>Type</th><th>Reliability</th>
              </tr>
            </thead>
            <tbody>
              {asList(req.data).map(s => (
                <tr key={s.id}>
                  <td>#{s.id}</td>
                  <td>{s.name}</td>
                  <td>{s.source_type}</td>
                  <td>{(s.reliability * 100).toFixed(0)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
