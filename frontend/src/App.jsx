import { lazy, Suspense, useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import Layout from "./components/Layout";
import Login from "./pages/Login";
import { clearAccessPassword } from "./api/client";
import "./App.css";

const Dashboard = lazy(() => import("./pages/Dashboard"));
const Memories = lazy(() => import("./pages/Memories"));
const Ingestion = lazy(() => import("./pages/Ingestion"));
const Sources = lazy(() => import("./pages/Sources"));
const Conflicts = lazy(() => import("./pages/Conflicts"));
const Timeline = lazy(() => import("./pages/Timeline"));
const KnowledgeGraph = lazy(() => import("./pages/KnowledgeGraph"));
const Search = lazy(() => import("./pages/Search"));
const Assistant = lazy(() => import("./pages/Assistant"));

export default function App() {
  const [authenticated, setAuthenticated] = useState(false);

  function logout() {
    clearAccessPassword();
    setAuthenticated(false);
  }

  if (!authenticated) {
    return (
      <Login onLogin={() => setAuthenticated(true)} />
    );
  }

  return (
    <BrowserRouter>
      <button
        className="mm-logout-button"
        onClick={logout}
      >
        Logout
      </button>

      <Suspense
        fallback={
          <div className="notice">
            Loading MemoryMesh AI...
          </div>
        }
      >
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Dashboard />} />
            <Route path="memories" element={<Memories />} />
            <Route path="ingestion" element={<Ingestion />} />
            <Route path="sources" element={<Sources />} />
            <Route path="conflicts" element={<Conflicts />} />
            <Route path="timeline" element={<Timeline />} />
            <Route path="graph" element={<KnowledgeGraph />} />
            <Route path="search" element={<Search />} />
            <Route path="assistant" element={<Assistant />} />
          </Route>
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}