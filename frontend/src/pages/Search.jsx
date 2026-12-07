import { useState } from "react";
import api from "../api/client";
import { Heading, Feedback, MemoryTable } from "../components/UI";
import { useRequest } from "../hooks/useRequest";
import { asList } from "../utils/asList";

export default function Search() {
  const req = useRequest();
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState("hybrid");
  const [history, setHistory] = useState(false);
  const [confidence, setConfidence] = useState(0);

  function submit(e) {
    e.preventDefault();

    req.run(() => api.post("/search", {
      query,
      mode,
      include_history: history,
      min_confidence: Number(confidence),
      limit: 20
    }));
  }

  return (
    <>
      <Heading title="Intelligent Memory Search"
        subtitle="Retrieve relevant knowledge using hybrid search." />

      <section className="panel">
        <form onSubmit={submit}>
          <label>Search Query
            <input required value={query}
              onChange={e => setQuery(e.target.value)}
              placeholder="Find Python version information..." />
          </label>

          <div className="form-grid">
            <label>Search Mode
              <select value={mode}
                onChange={e => setMode(e.target.value)}>
                <option value="hybrid">Hybrid</option>
                <option value="semantic">Semantic</option>
                <option value="keyword">Keyword</option>
              </select>
            </label>

            <label>Minimum Confidence
              <input type="number" min="0" max="1" step="0.1"
                value={confidence}
                onChange={e => setConfidence(e.target.value)} />
            </label>
          </div>

          <label className="inline-label">
            <input type="checkbox" checked={history}
              onChange={e => setHistory(e.target.checked)} />
            Include Historical Knowledge
          </label>

          <button disabled={req.loading}>Search Memories</button>
        </form>

        <Feedback request={req} />

        {req.data && (
          <>
            <p>{req.data.count} results · {req.data.effective_mode}</p>
            {req.data.warning && (
              <div className="notice">{req.data.warning}</div>
            )}
            <MemoryTable memories={asList(req.data)} />
          </>
        )}
      </section>
    </>
  );
}
