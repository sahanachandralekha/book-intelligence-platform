import { NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import QA from "./pages/QA";

const navClass = ({ isActive }) =>
  `rounded-full px-4 py-2 text-sm font-semibold transition ${
    isActive ? "bg-ink text-white" : "bg-white/70 text-ink hover:bg-white"
  }`;

export default function App() {
  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top_left,_rgba(15,118,110,0.16),_transparent_32%),linear-gradient(180deg,_#f8fafc_0%,_#eef6f5_100%)] text-ink">
      <header className="border-b border-slate-200/70 bg-white/70 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <div>
            <p className="font-display text-3xl">Book Intelligence Platform</p>
            <p className="text-sm text-slate-600">Scraping, enrichment, recommendations, and RAG Q&A</p>
          </div>
          <nav className="flex gap-3">
            <NavLink to="/" className={navClass} end>
              Dashboard
            </NavLink>
            <NavLink to="/qa" className={navClass}>
              Q&A
            </NavLink>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/qa" element={<QA />} />
        </Routes>
      </main>
    </div>
  );
}
