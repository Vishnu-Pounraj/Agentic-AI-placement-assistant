import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import ProgressBar from "../components/ProgressBar";
import { useAuth } from "../context/AuthContext";

export default function RoadmapPage() {
  const { user, refreshUser } = useAuth();
  const [modules, setModules] = useState([]);
  const [role, setRole] = useState(user?.profile?.target_role || "Software Engineer");
  const [weeks, setWeeks] = useState(4);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");

  const loadRoadmap = () => {
    apiFetch("/api/roadmap").then((d) => setModules(d.modules || [])).catch(() => {});
  };

  useEffect(() => {
    loadRoadmap();
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError("");
    setMsg("");
    setBusy(true);
    try {
      const data = await apiFetch("/api/roadmap/generate", {
        method: "POST",
        body: { target_role: role, weeks: Number(weeks) },
      });
      setModules(data.modules || []);
      setMsg(`Created "${data.roadmap_name}"!`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const updateStatus = async (id, status) => {
    setError("");
    try {
      const data = await apiFetch(`/api/roadmap/${id}`, {
        method: "PATCH",
        body: { status },
      });
      setModules((prev) => prev.map((m) => (m.id === id ? data.module : m)));
      if (data.gamification?.xp_awarded) {
        setMsg(`Module completed! +${data.gamification.xp_awarded} XP`);
        refreshUser();
      }
    } catch (err) {
      setError(err.message);
    }
  };

  const doneCount = modules.filter((m) => m.status === "completed").length;

  return (
    <div>
      <h1>🗺️ Personalized Learning Roadmap</h1>
      <p className="pp-muted">Powered by the Roadmap Agent using your resume skills and latest job-match gaps.</p>
      {msg && <div className="pp-alert pp-alert-success">{msg}</div>}
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      <div className="pp-card">
        <form className="pp-row" onSubmit={handleGenerate}>
          <input className="pp-input" style={{ flex: 1, minWidth: 220 }} value={role} onChange={(e) => setRole(e.target.value)} placeholder="Target Role" />
          <select className="pp-select" style={{ width: 130 }} value={weeks} onChange={(e) => setWeeks(e.target.value)}>
            {[2, 4, 6, 8, 12].map((w) => <option key={w} value={w}>{w} Weeks</option>)}
          </select>
          <button type="submit" className="pp-btn pp-btn-primary" disabled={busy}>
            {busy ? "Generating Plan..." : "Generate Roadmap"}
          </button>
        </form>
      </div>

      {modules.length > 0 && (
        <>
          <div className="pp-card pp-spacer">
            <ProgressBar
              label={modules[0]?.roadmap_name || "Study Progress"}
              value={doneCount}
              max={modules.length}
              rightText={`${doneCount} / ${modules.length} completed`}
            />
          </div>
          <div className="pp-grid-2 pp-spacer">
            {modules.map((m) => (
              <div key={m.id} className="pp-card pp-card-glow-cyan">
                <div className="pp-between">
                  <span className="pp-pill">Week {m.week_number}</span>
                  <select
                    className="pp-select"
                    style={{ width: 150, padding: "0.3rem 0.5rem" }}
                    value={m.status}
                    onChange={(e) => updateStatus(m.id, e.target.value)}
                  >
                    <option value="pending">Pending</option>
                    <option value="in_progress">In Progress</option>
                    <option value="completed">Completed (+35 XP)</option>
                  </select>
                </div>
                <h3 style={{ margin: "0.65rem 0 0.25rem" }}>{m.module_title}</h3>
                {m.topic_focus && <div className="pp-muted" style={{ marginBottom: "0.5rem" }}>Focus: {m.topic_focus}</div>}
                <ul style={{ margin: "0.4rem 0 0", paddingLeft: "1.2rem", fontSize: "0.88rem" }}>
                  {(m.resources || []).map((r, i) => <li key={i}>{r}</li>)}
                </ul>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
