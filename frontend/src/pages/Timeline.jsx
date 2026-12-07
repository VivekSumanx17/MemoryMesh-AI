import { useEffect, useState } from "react";
import api from "../api/client";
import { Heading, Feedback, Status } from "../components/UI";
import { useRequest } from "../hooks/useRequest";
import { asList } from "../utils/asList";

export default function Timeline() {
  const req = useRequest();
  const entities = useRequest();
  const { run: loadEntities } = entities;
  const [entity, setEntity] = useState("");
  const [attribute, setAttribute] = useState("");
  const [date, setDate] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => {
      loadEntities(() => api.get("/temporal/entities"));
    }, 0);

    return () => clearTimeout(timer);
  }, [loadEntities]);

  function load(historical) {
    const params = {
      entity,
      ...(attribute ? { attribute } : {})
    };

    req.run(() => historical
      ? api.post("/temporal/query", {
          ...params,
          as_of: new Date(date).toISOString()
        })
      : api.get("/temporal/timeline", { params })
    );
  }

  return (
    <>
      <Heading title="Temporal Intelligence"
        subtitle="Explore how knowledge changes over time." />

      <section className="panel">
        <div className="form-grid">
          <label>Entity
            <input list="entities" value={entity}
              onChange={e => setEntity(e.target.value)}
              placeholder="Server A" />
            <datalist id="entities">
              {asList(entities.data).map((item,i) => (
                <option key={i}
                  value={typeof item === "string" ? item : item.entity} />
              ))}
            </datalist>
          </label>

          <label>Attribute (optional)
            <input value={attribute}
              onChange={e => setAttribute(e.target.value)}
              placeholder="python_version" />
          </label>

          <label>Historical Date
            <input type="datetime-local" value={date}
              onChange={e => setDate(e.target.value)} />
          </label>
        </div>

        <div className="toolbar">
          <button disabled={!entity.trim() || req.loading}
            onClick={() => load(false)}>
            Show Timeline
          </button>

          <button disabled={!entity.trim() || !date || req.loading}
            onClick={() => load(true)}>
            Knowledge at Selected Date
          </button>
        </div>

        <Feedback request={req} />

        <div className="timeline">
          {asList(req.data).map((m,i) => (
            <article className="timeline-item" key={m.id ?? i}>
              <Status value={m.status} />
              <h3>{m.entity} — {m.attribute}</h3>
              <h2>{m.value}</h2>
              <p>Valid from: {m.valid_from || "Unknown"}</p>
              <p>Valid until: {m.valid_to || "Open-ended"}</p>
              <p>Source: #{m.source_id}</p>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
