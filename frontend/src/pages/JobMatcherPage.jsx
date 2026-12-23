import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import NeonRing from "../components/NeonRing";
import ProgressBar from "../components/ProgressBar";
import { useAuth } from "../context/AuthContext";

export default function JobMatcherPage() {
  const { refreshUser } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [history, setHistory] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState("");
  const [customJd, setCustomJd] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [roleTitle, setRoleTitle] = useState("");
  const [language, setLanguage] = useState("en");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const loadData = () => {
    apiFetch("/api/jobs").then((d) => setJobs(d.jobs || [])).catch(() => {});
    apiFetch("/api/jobs/matches").then((d) => setHistory(d.matches || [])).catch(() => {});
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleMatch = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const body = selectedJobId
        ? { job_description_id: Number(selectedJobId), language, include_ai_advice: true }
        : { custom_jd_text: customJd, company_name: companyName || "Custom Company", role_title: roleTitle || "Custom Role", language, include_ai_advice: true };
      const data = await apiFetch("/api/jobs/match", { method: "POST", body });
      setResult(data);
      loadData();
      refreshUser();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <h1>🎯 Job Description Matcher</h1>
      <p className="pp-muted">Hybrid matching via TF-IDF + Skill Overlap + Local Multilingual Embeddings + Career Agent advice.</p>
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      <div className="pp-card">
        <form className="pp-form" onSubmit={handleMatch}>
          <div className="pp-grid-2">
            <div className="pp-field">
              <label>Pick a Saved / Seeded Job Description</label>
              <select className="pp-select" value={selectedJobId} onChange={(e) => setSelectedJobId(e.target.value)}>
                <option value="">-- Or paste a custom JD below --</option>
                {jobs.map((j) => (
                  <option key={j.id} value={j.id}>{j.company_name} – {j.role_title}</option>
                ))}
              </select>
            </div>
            <div className="pp-field">
              <label>Career Advice Language</label>
              <select className="pp-select" value={language} onChange={(e) => setLanguage(e.target.value)}>
                <option value="en">English</option>
                <option value="bilingual">Tamil + English</option>
                <option value="ta">தமிழ் (Tamil)</option>
              </select>
            </div>
          </div>

          {!selectedJobId && (
            <>
              <div className="pp-grid-2">
                <div className="pp-field">
                  <label>Company Name</label>
                  <input className="pp-input" value={companyName} onChange={(e) => setCompanyName(e.target.value)} placeholder="e.g., Freshworks" />
                </div>
                <div className="pp-field">
                  <label>Role Title</label>
                  <input className="pp-input" value={roleTitle} onChange={(e) => setRoleTitle(e.target.value)} placeholder="e.g., Backend Engineer" />
                </div>
              </div>
              <div className="pp-field">
                <label>Paste Job Description</label>
                <textarea className="pp-textarea" value={customJd} onChange={(e) => setCustomJd(e.target.value)} placeholder="Paste full job description requirements here..." />
              </div>
            </>
          )}

          <button type="submit" className="pp-btn pp-btn-primary" disabled={busy}>
            {busy ? "Computing Match & Career Advice..." : "Analyze Job Match (+20 XP)"}
          </button>
        </form>
      </div>

      {result && (
        <div className="pp-card pp-spacer pp-animate-pop">
          <div className="pp-between" style={{ marginBottom: "0.9rem" }}>
            <h3 className="pp-card-title" style={{ margin: 0 }}>{result.company_name} – {result.role_title}</h3>
            <NeonRing value={result.match_score} max={100} size={70} color={result.match_score >= 70 ? "var(--success)" : "var(--warning)"} label={`${Math.round(result.match_score)}%`} sublabel="Match" />
          </div>
          <div className="pp-grid-3" style={{ marginBottom: "1rem" }}>
            <ProgressBar label="TF-IDF Similarity" value={result.tfidf_score} />
            <ProgressBar label="Skill Overlap" value={result.skill_overlap_score} />
            <ProgressBar label="Semantic Embeddings" value={result.semantic_score} />
          </div>
          <div className="pp-grid-2">
            <div>
              <strong>✅ Matched Skills</strong>
              <div className="pp-pills-wrap" style={{ marginTop: "0.4rem" }}>
                {(result.matched_skills || []).length === 0 ? <span className="pp-muted">None</span> : result.matched_skills.map((s) => <span key={s} className="pp-pill pp-pill-success">{s}</span>)}
              </div>
            </div>
            <div>
              <strong>⚠️ Missing Skills</strong>
              <div className="pp-pills-wrap" style={{ marginTop: "0.4rem" }}>
                {(result.missing_skills || []).length === 0 ? <span className="pp-pill pp-pill-success">All core skills matched!</span> : result.missing_skills.map((s) => <span key={s} className="pp-pill pp-pill-danger">{s}</span>)}
              </div>
            </div>
          </div>
          {result.career_recommendations && (
            <div className="pp-alert pp-alert-info pp-spacer" style={{ whiteSpace: "pre-wrap" }}>
              <strong>Career Agent Advice:</strong>
              <div style={{ marginTop: "0.4rem" }}>{result.career_recommendations}</div>
            </div>
          )}
        </div>
      )}

      {history.length > 0 && (
        <div className="pp-card pp-spacer">
          <h3 className="pp-card-title">Recent Match History</h3>
          <div className="pp-table-wrap">
            <table className="pp-table">
              <thead><tr><th>Company</th><th>Role</th><th>Score</th><th>Missing</th></tr></thead>
              <tbody>
                {history.map((m) => (
                  <tr key={m.id}>
                    <td>{m.company_name}</td>
                    <td>{m.role_title}</td>
                    <td><span className="pp-pill">{m.match_score}%</span></td>
                    <td>{(m.missing_skills || []).join(", ") || "None"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
