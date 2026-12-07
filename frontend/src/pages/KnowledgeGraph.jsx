import { useEffect, useState, useMemo } from "react";
import ForceGraph2D from "react-force-graph-2d";
import api from "../api/client";
import { Heading, Feedback, Result } from "../components/UI";
import { useRequest } from "../hooks/useRequest";

export default function KnowledgeGraph() {
  const req = useRequest();
  const { run } = req;
  const [entity, setEntity] = useState("");
  const [history, setHistory] = useState(false);
  const [selected, setSelected] = useState(null);

  function load() {
    setSelected(null);

    req.run(() => api.get(
      entity.trim()
        ? `/graph/entity/${encodeURIComponent(entity.trim())}`
        : "/graph",
      { params: { include_history: history } }
    ));
  }

  useEffect(() => {
    const timer = setTimeout(() => {
      run(() => api.get("/graph", {
        params: { include_history: false }
      }));
    }, 0);

    return () => clearTimeout(timer);
  }, [run]);

  const graph = useMemo(() => {
    const data = req.data?.graph || req.data || {};
    const nodes = (data.nodes || []).map(n => ({ ...n }));
    const ids = new Set(nodes.map(n => n.id));

    const links = (data.edges || data.links || []).map(e => ({
      ...e,
      source: e.source ?? e.source_id ?? e.from,
      target: e.target ?? e.target_id ?? e.to
    })).filter(e =>
      ids.has(e.source) && ids.has(e.target)
    );

    return { nodes, links };
  }, [req.data]);

  return (
    <>
      <Heading title="Knowledge Graph"
        subtitle="Visualize entities, evidence and knowledge relationships." />

      <section className="panel">
        <div className="toolbar">
          <input placeholder="Filter by entity" value={entity}
            onChange={e => setEntity(e.target.value)} />

          <label className="inline-label">
            <input type="checkbox" checked={history}
              onChange={e => setHistory(e.target.checked)} />
            Include History
          </label>

          <button onClick={load} disabled={req.loading}>
            Load Graph
          </button>
        </div>

        <Feedback request={req} />

        <p>{graph.nodes.length} nodes · {graph.links.length} relationships</p>

        <div className="graph-container">
          {graph.nodes.length > 0 && (
            <ForceGraph2D
              graphData={graph}
              width={Math.min(1000, Math.max(280, window.innerWidth - 330))}
              height={480}
              backgroundColor="#0b1220"
              nodeAutoColorBy="type"
              nodeLabel={n => n.label || n.name || String(n.id)}
              linkColor={() => "#64748b"}
              linkDirectionalArrowLength={4}
              linkDirectionalArrowRelPos={1}
              onNodeClick={setSelected}
              cooldownTicks={100}
            />
          )}
        </div>

        {selected && (
          <section className="panel">
            <h2>Selected Node</h2>
            <Result data={selected} />
          </section>
        )}

        {req.data && !graph.nodes.length && (
          <Result data={req.data} />
        )}
      </section>
    </>
  );
}
