
import { useEffect, useState } from "react";
import { BrainCircuit, Database, Server } from "lucide-react";
import api from "./api/client";
import "./App.css";

function App() {
  const [status, setStatus] = useState("Connecting");
  const [system, setSystem] = useState(null);

  async function checkBackend() {
    setStatus("Connecting");

    try {
      const [healthResponse, systemResponse] =
        await Promise.all([
          api.get("/health"),
          api.get("/system"),
        ]);

      setStatus(
        healthResponse.data.status === "healthy"
          ? "Connected"
          : "Disconnected"
      );

      setSystem(systemResponse.data);
    } catch (error) {
      console.error(error);
      setStatus("Disconnected");
      setSystem(null);
    }
  }

  useEffect(() => {
    checkBackend();
  }, []);

  return (
    <main className="dashboard">
      <header className="header">
        <div className="brand">
          <BrainCircuit size={38} />
          <div>
            <h1>MemoryMesh AI</h1>
            <p>Intelligent Long-Term Memory Engine</p>
          </div>
        </div>

        <span className={`status ${status.toLowerCase()}`}>
          {status === "Connected"
            ? "Backend Connected"
            : status}
        </span>
      </header>

      <section className="hero">
        <h2>AI That Remembers, Reasons and Evolves.</h2>
        <p>
          Conflict-aware memory with temporal reasoning,
          source verification and knowledge graphs.
        </p>
      </section>

      <section className="cards">
        <div className="card">
          <Server />
          <h3>Backend</h3>
          <p>{status}</p>
        </div>

        <div className="card">
          <Database />
          <h3>Database</h3>
          <p>Phase 2 Pending</p>
        </div>

        <div className="card">
          <BrainCircuit />
          <h3>AI Engine</h3>
          <p>Phase 3 Pending</p>
        </div>
      </section>

      <section className="features">
        <h2>Planned System Capabilities</h2>

        <div className="feature-grid">
          {system?.features?.map((feature) => (
            <div className="feature" key={feature}>
              {feature}
            </div>
          ))}
        </div>

        <button onClick={checkBackend}>
          Check Backend Connection
        </button>
      </section>
    </main>
  );
}

export default App;
