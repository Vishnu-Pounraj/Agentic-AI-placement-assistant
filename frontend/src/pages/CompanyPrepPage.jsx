import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import { useAuth } from "../context/AuthContext";

const ROUNDS = ["all", "aptitude", "coding", "technical", "hr", "system_design"];

export default function CompanyPrepPage() {
  const { refreshUser } = useAuth();
  const [companies, setCompanies] = useState([]);
  const [selected, setSelected] = useState("TCS");
  const [roundFilter, setRoundFilter] = useState("all");
  const [questions, setQuestions] = useState([]);
  const [aiPack, setAiPack] = useState(null);
  const [roleTitle, setRoleTitle] = useState("Software Engineer");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/company/list").then((d) => setCompanies(d.companies || [])).catch(() => {});
  }, []);

  const loadQuestions = (comp, rnd) => {
    const qs = rnd && rnd !== "all" ? `?round_type=${encodeURIComponent(rnd)}` : "";
    apiFetch(`/api/company/${encodeURIComponent(comp)}/questions${qs}`)
      .then((d) => setQuestions(d.questions || []))
      .catch(() => {});
  };

  useEffect(() => {
    loadQuestions(selected, roundFilter);
  }, [selected, roundFilter]);

  const handlePrepare = async () => {
    setError("");
    setBusy(true);
    try {
      const data = await apiFetch("/api/company/prepare", {
        method: "POST",
        body: { company_name: selected, role_title: roleTitle },
      });
      setAiPack(data);
      loadQuestions(selected, roundFilter);
      refreshUser();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <h1>🏢 Company Preparation Agent</h1>
      <p className="pp-muted">Curated recruiter question bank + AI-tailored exam pattern and fresh practice sets.</p>
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      <div className="pp-card">
        <div className="pp-row">
          <select className="pp-select" style={{ width: 180 }} value={selected} onChange={(e) => { setSelected(e.target.value); setAiPack(null); }}>
            {companies.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <input className="pp-input" style={{ flex: 1, minWidth: 180 }} value={roleTitle} onChange={(e) => setRoleTitle(e.target.value)} placeholder="Target Role" />
          <button type="button" className="pp-btn pp-btn-primary" onClick={handlePrepare} disabled={busy}>
            {busy ? "Generating Pack..." : "AI Prepare Pack (+25 XP)"}
          </button>
        </div>
        <div className="pp-tabs" style={{ marginTop: "1rem", marginBottom: 0 }}>
          {ROUNDS.map((r) => (
            <button key={r} type="button" className={`pp-tab ${roundFilter === r ? "active" : ""}`} onClick={() => setRoundFilter(r)}>
              {r.replace("_", " ").toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {aiPack && (
        <div className="pp-card pp-spacer pp-animate-pop pp-card-glow-cyan" style={{ background: "var(--info-soft)", borderColor: "var(--info-border)" }}>
          <h3 className="pp-card-title">{aiPack.company_name} Exam Pattern</h3>
          <p style={{ marginTop: 0 }}>{aiPack.exam_pattern}</p>
          <div className="pp-pills-wrap">
            {(aiPack.focus_topics || []).map((t, i) => <span key={i} className="pp-pill">{t}</span>)}
          </div>
        </div>
      )}

      <div className="pp-spacer" style={{ display: "flex", flexDirection: "column", gap: "0.85rem" }}>
        {questions.length === 0 ? (
          <div className="pp-card pp-muted">No saved questions for this filter yet. Click "AI Prepare Pack" to generate tailored questions!</div>
        ) : (
          questions.map((q) => (
            <div key={q.id} className="pp-card pp-card-glow-violet">
              <div className="pp-between" style={{ marginBottom: "0.45rem" }}>
                <div className="pp-row">
                  <span className="pp-pill">{q.round_type}</span>
                  <span className={`pp-pill ${q.difficulty === "hard" ? "pp-pill-danger" : q.difficulty === "easy" ? "pp-pill-success" : "pp-pill-warning"}`}>
                    {q.difficulty}
                  </span>
                </div>
                <span className="pp-muted" style={{ fontSize: "0.78rem" }}>{q.source_tag}</span>
              </div>
              <strong style={{ display: "block", marginBottom: "0.45rem" }}>{q.question_text}</strong>
              {q.ideal_answer && (
                <details>
                  <summary style={{ cursor: "pointer", color: "var(--brand-primary)", fontWeight: 600, fontSize: "0.88rem" }}>View Ideal Answer</summary>
                  <p style={{ margin: "0.45rem 0 0", color: "var(--text-secondary)", fontSize: "0.9rem" }}>{q.ideal_answer}</p>
                </details>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
