import { useEffect, useState } from "react";
import api from "../api/client";
import {
  Heading, Feedback, useRequest, Result
} from "../components/UI";

export default function Conflicts() {
  const req = useRequest();
  const action = useRequest();
  const [tab, setTab] = useState("conflicts");

  function load(name) {
    setTab(name);
    req.run(() => api.get(`/resolution/${name}`, {
      params: { limit: 50 }
    }));
  }

  useEffect(() => { load("conflicts"); }, []);

  async function resolve(preview) {
    const result = await action.run(() =>
      api.post(
        preview ? "/resolution/preview" : "/resolution/process",
        null,
        { params: { limit: 50 } }
      )
    );

    if (result && !preview) load(tab);
  }

  return (
    <>
      <Heading title="Conflict Resolution"
        subtitle="Detect contradictions and resolve pending knowledge." />

      <section className="panel">
        <h2>Resolution Engine</h2>
        <div className="toolbar">
          <button disabled={action.loading}
            onClick={() => resolve(true)}>
            Preview Decisions
          </button>

          <button disabled={action.loading}
            onClick={() => resolve(false)}>
            Process Pending Memories
          </button>
        </div>

        <Feedback request={action} />
        <Result data={action.data} />
      </section>

      <section className="panel">
        <div className="toolbar">
          {["conflicts","quarantined","logs"].map(name => (
            <button key={name}
              className={tab === name ? "primary" : "secondary"}
              onClick={() => load(name)}>
              {name}
            </button>
          ))}
        </div>

        <Feedback request={req} />
        <Result data={req.data} />
      </section>
    </>
  );
}
