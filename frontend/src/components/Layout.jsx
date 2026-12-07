import { useEffect, useState } from "react";
import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import api, { isDemoMode } from "../api/client";

export default function Layout() {
  const [connected, setConnected] = useState(null);

  useEffect(() => {
    api.get("/health")
      .then(r => setConnected(r.data.status === "healthy"))
      .catch(() => setConnected(false));
  }, []);

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="workspace">
        <header className="topbar">
          <span>
            {isDemoMode()
              ? "Public Demo Workspace | Guest Mode"
              : "Memory Intelligence Workspace"}
          </span>
          <span className={connected ? "online" : "offline"}>
            {connected === null
              ? "Connecting..."
              : connected
              ? "● Backend Connected"
              : "● Backend Disconnected"}
          </span>
        </header>

        <div className="page-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
