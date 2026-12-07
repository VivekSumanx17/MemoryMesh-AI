import { useEffect, useState } from "react";
import api from "../api/client";
import { Heading, Feedback, Result } from "../components/UI";
import { useRequest } from "../hooks/useRequest";
import { asList } from "../utils/asList";

export default function Ingestion() {
  const sources = useRequest();
  const { run: loadSources } = sources;
  const req = useRequest();
  const [source, setSource] = useState("");
  const [text, setText] = useState("");
  const [observed, setObserved] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => {
      loadSources(() => api.get("/sources"));
    }, 0);

    return () => clearTimeout(timer);
  }, [loadSources]);

  function submit(preview) {
    if (!source || !text.trim()) return;

    const payload = {
      text: text.trim(),
      source_id: Number(source),
      mode: "gemini"
    };

    if (observed) {
      payload.observed_at = new Date(observed).toISOString();
    }

    req.run(() => api.post(
      preview ? "/ingest/preview" : "/ingest",
      payload
    ));
  }

  return (
    <>
      <Heading title="AI Memory Ingestion"
        subtitle="Transform raw information into structured knowledge." />

      <section className="panel">
        <label>Knowledge Source
          <select value={source}
            onChange={e => setSource(e.target.value)}>
            <option value="">Select a source</option>
            {asList(sources.data).map(s => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </select>
        </label>

        <Feedback request={sources} />

        <label>Observed At (optional)
          <input type="datetime-local" value={observed}
            onChange={e => setObserved(e.target.value)} />
        </label>

        <label>Raw Knowledge
          <textarea rows={7} value={text}
            placeholder="Server A migrated from Python 3.10 to Python 3.12 in production."
            onChange={e => setText(e.target.value)} />
        </label>

        <div className="toolbar">
          <button disabled={req.loading || !source || !text.trim()}
            onClick={() => submit(true)}>
            Preview Extraction
          </button>

          <button disabled={req.loading || !source || !text.trim()}
            onClick={() => submit(false)}>
            Ingest Knowledge
          </button>
        </div>

        <Feedback request={req} />
        <Result data={req.data} />
      </section>
    </>
  );
}
