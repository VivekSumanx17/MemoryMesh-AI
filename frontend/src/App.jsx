import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import Memories from "./pages/Memories";
import Ingestion from "./pages/Ingestion";
import Sources from "./pages/Sources";
import Conflicts from "./pages/Conflicts";
import Timeline from "./pages/Timeline";
import KnowledgeGraph from "./pages/KnowledgeGraph";
import Search from "./pages/Search";
import Assistant from "./pages/Assistant";
import "./App.css";

export default function App() {
  return (
    <BrowserRouter>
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
    </BrowserRouter>
  );
}
