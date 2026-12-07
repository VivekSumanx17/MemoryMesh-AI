import { useEffect, useState, useCallback } from "react";
import {
  BarChart, Bar, XAxis, YAxis,
  CartesianGrid, Tooltip, ResponsiveContainer
} from "recharts";
import api from "../api/client";
import { Heading, MemoryTable } from "../components/UI";
import { asList } from "../utils/asList";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [memories, setMemories] = useState([]);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setError("");
    try {
      const [s, m] = await Promise.all([
        api.get("/resolution/stats"),
        api.get("/memories")
      ]);
      setStats(s.data);
      setMemories(asList(m.data));
    } catch (err) {
      setError(err.message);
    }
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      load();
    }, 0);

    return () => clearTimeout(timer);
  }, [load]);

  const keys = [
    "total", "active", "historical", "pending",
    "disputed", "quarantined", "rejected"
  ];

  const chart = keys.slice(1).map(key => ({
    name: key,
    count: stats?.[key] ?? 0
  }));

  return (
    <>
      <Heading
        title="Intelligence Overview"
        subtitle="Monitor the health and evolution of your AI memory."
      />

      <div className="hero-panel">
        <h2>AI that remembers, reasons and evolves.</h2>
        <p>
          Conflict-aware knowledge with temporal reasoning
          and evidence-backed intelligence.
        </p>
        <button onClick={load}>Refresh dashboard</button>
      </div>

      {error && <div className="error">{error}</div>}

      <div className="stats-grid">
        {keys.map(key => (
          <div className="stat-card" key={key}>
            <span>{key}</span>
            <strong>{stats?.[key] ?? "—"}</strong>
          </div>
        ))}
      </div>

      <section className="panel">
        <h2>Memory Distribution</h2>
        {stats && (
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={chart}>
              <CartesianGrid stroke="#24324a" vertical={false} />
              <XAxis dataKey="name" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" allowDecimals={false} />
              <Tooltip contentStyle={{ background: "#172136" }} />
              <Bar dataKey="count" fill="#818cf8" radius={[5,5,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        )}
      </section>

      <section className="panel">
        <h2>Recent Memories</h2>
        <MemoryTable memories={
          [...memories].sort((a,b) => b.id-a.id).slice(0,8)
        } />
      </section>
    </>
  );
}
