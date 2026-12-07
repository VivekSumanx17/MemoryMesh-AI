import { NavLink } from "react-router-dom";
import {
  BrainCircuit, LayoutDashboard, Database,
  FileInput, ShieldAlert, History, Network,
  Search, MessageSquare, Layers
} from "lucide-react";

const links = [
  ["/", "Dashboard", LayoutDashboard],
  ["/memories", "Memories", Database],
  ["/ingestion", "Ingestion", FileInput],
  ["/sources", "Sources", Layers],
  ["/conflicts", "Conflicts", ShieldAlert],
  ["/timeline", "Timeline", History],
  ["/graph", "Knowledge Graph", Network],
  ["/search", "Search", Search],
  ["/assistant", "AI Assistant", MessageSquare],
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <BrainCircuit size={34} />
        <div>
          <strong>MemoryMesh</strong>
          <small>INTELLIGENCE ENGINE</small>
        </div>
      </div>

      <div className="nav-heading">WORKSPACE</div>

      <nav>
        {links.map(([path, label, Icon]) => (
          <NavLink
            key={path}
            to={path}
            end={path === "/"}
            className={({ isActive }) =>
              isActive ? "nav-link selected" : "nav-link"
            }
          >
            <Icon size={19} />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        MemoryMesh AI v1.0
      </div>
    </aside>
  );
}
