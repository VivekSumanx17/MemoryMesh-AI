import { lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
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
  return (
    <BrowserRouter>
      <Suspense fallback={
        <div className="notice">Loading MemoryMesh AI...</div>
      }>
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
