import React, { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch } from "../api/client";
import ConfettiBurst from "../components/ConfettiBurst";
import NeonRing from "../components/NeonRing";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

export default function ResumeLabPage() {
  const { refreshUser } = useAuth();
  const { chartPalette } = useTheme();
  const [resumes, setResumes] = useState([]);
  const [selected, setSelected] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [celebrate, setCelebrate] = useState(false);

  const [ragQuery, setRagQuery] = useState("");
  const [ragLang, setRagLang] = useState("en");
  const [ragAnswer, setRagAnswer] = useState(null);
  const [ragBusy, setRagBusy] = useState(false);

  const loadList = async (pickId = null) => {
    try {
      const data = await apiFetch("/api/resumes");
      const list = data.resumes || [];
      setResumes(list);
      if (pickId) {
        const detail = await apiFetch(`/api/resumes/${pickId}`);
        setSelected(detail);
      } else if (list.length > 0 && !selected) {
        const detail = await apiFetch(`/api/resumes/${list[0].id}`);
        setSelected(detail);
      }
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadList();
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setNotice("");
    setUploading(true);
    try {
      const form = new FormData();
      form.append("file", file);
      const data = await apiFetch("/api/resumes/upload", { method: "POST", body: form, isFormData: true });
      setSelected(data.resume);
      setNotice(`Analyzed ${data.resume.original_filename}! ATS Score: ${data.resume.ats_score}% (+${data.gamification?.xp_awarded || 50} XP)`);
      setCelebrate(true);
      setTimeout(() => setCelebrate(false), 2000);
      await loadList(data.resume.id);
      refreshUser();
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  };

  const handleRag = async (e) => {
    e.preventDefault();
    if (!selected || !ragQuery.trim()) return;
    setError("");
    setRagBusy(true);
    try {
      const data = await apiFetch(`/api/resumes/${selected.id}/rag-query`, {
        method: "POST",
        body: { query: ragQuery.trim(), language: ragLang },
      });
      setRagAnswer(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setRagBusy(false);
    }
  };

  const components = selected?.ats_breakdown?.components || {};
  const chartData = Object.entries(components).map(([k, v]) => ({
    name: k.replace(/_/g, " ").replace(/\b\w/g, (m) => m.toUpperCase()),
    score: v.score,
    max: v.max,
  }));

  return (
    <div>
      <ConfettiBurst show={celebrate} />
      <h1>📄 Resume Lab & RAG</h1>
      <p className="pp-muted">Upload your PDF resume for text extraction, skill detection, deterministic ATS scoring, and ChromaDB RAG Q&A.</p>

      {error && <div className="pp-alert pp-alert-error">{error}</div>}
      {notice && <div className="pp-alert pp-alert-success">{notice}</div>}

      <div className="pp-card pp-dropzone">
        <div style={{ fontSize: "2rem", marginBottom: "0.35rem" }}>📤</div>
        <strong>Upload Resume PDF (max 5 MB)</strong>
        <div className="pp-muted" style={{ margin: "0.25rem 0 0.75rem" }}>Validated with extension + %PDF- magic bytes</div>
        <label className="pp-btn pp-btn-primary">
          {uploading ? "Analyzing PDF..." : "Choose PDF File"}
          <input type="file" accept=".pdf,application/pdf" hidden onChange={handleUpload} disabled={uploading} />
        </label>
      </div>

      {resumes.length > 0 && (
        <div className="pp-row pp-spacer">
          <span className="pp-muted">Uploaded Resumes:</span>
          {resumes.map((r) => (
            <button
              key={r.id}
              type="button"
              className={`pp-btn pp-btn-sm ${selected?.id === r.id ? "pp-btn-primary" : "pp-btn-secondary"}`}
              onClick={() => apiFetch(`/api/resumes/${r.id}`).then(setSelected)}
            >
              {r.original_filename} ({r.ats_score}%)
            </button>
          ))}
        </div>
      )}

      {selected && (
        <>
          <div className="pp-grid-2 pp-spacer">
            <div className="pp-card">
              <div className="pp-between">
                <h3 className="pp-card-title" style={{ margin: 0 }}>ATS-Style Score Breakdown</h3>
                <NeonRing value={selected.ats_score} max={100} size={68} color={selected.ats_score >= 75 ? "var(--success)" : "var(--warning)"} label={`${Math.round(selected.ats_score)}%`} />
              </div>
              <div style={{ width: "100%", height: 240, marginTop: "0.75rem" }}>
                <ResponsiveContainer>
                  <BarChart data={chartData} layout="vertical" margin={{ left: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke={chartPalette.grid} />
                    <XAxis type="number" domain={[0, 30]} stroke={chartPalette.axis} />
                    <YAxis type="category" dataKey="name" width={135} stroke={chartPalette.tick} tick={{ fontSize: 11 }} />
                    <Tooltip contentStyle={chartPalette.tooltip} />
                    <Bar dataKey="score" fill={chartPalette.primary} radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              {(selected.ats_breakdown?.tips || []).length > 0 && (
                <div>
                  <strong style={{ fontSize: "0.9rem" }}>Actionable Fixes</strong>
                  <ul style={{ margin: "0.35rem 0 0", paddingLeft: "1.2rem", fontSize: "0.88rem" }}>
                    {selected.ats_breakdown.tips.map((tip, i) => <li key={i}>{tip}</li>)}
                  </ul>
                </div>
              )}
            </div>

            <div className="pp-card">
              <h3 className="pp-card-title">Detected Skills ({selected.skills?.length || 0})</h3>
              <div className="pp-pills-wrap" style={{ marginBottom: "1rem" }}>
                {(selected.skills || []).length === 0 ? (
                  <span className="pp-muted">No taxonomy skills detected yet.</span>
                ) : (
                  selected.skills.map((s) => (
                    <span key={s.id} className="pp-pill">
                      {s.skill_name} <small style={{ opacity: 0.7 }}>({s.frequency})</small>
                    </span>
                  ))
                )}
              </div>
              <div className="pp-muted" style={{ marginBottom: "0.4rem" }}>
                RAG Index Status: <strong>{selected.is_indexed_rag ? "Indexed in ChromaDB ✅" : "Lexical Fallback Active"}</strong>
              </div>
              <strong style={{ fontSize: "0.88rem" }}>Extracted Text Preview</strong>
              <div className="pp-pre" style={{ marginTop: "0.4rem" }}>
                {selected.extracted_text || "(No extractable text found — ensure PDF is text-based, not scanned image.)"}
              </div>
            </div>
          </div>

          <div className="pp-card pp-spacer">
            <h3 className="pp-card-title">Ask Your Resume (Resume Agent + RAG)</h3>
            <form className="pp-row" onSubmit={handleRag}>
              <input
                className="pp-input"
                style={{ flex: 1, minWidth: 220 }}
                placeholder="e.g., What are my strongest backend projects? What should I highlight for Zoho?"
                value={ragQuery}
                onChange={(e) => setRagQuery(e.target.value)}
              />
              <select className="pp-select" style={{ width: 150 }} value={ragLang} onChange={(e) => setRagLang(e.target.value)}>
                <option value="en">English</option>
                <option value="bilingual">Tamil + EN</option>
                <option value="ta">தமிழ்</option>
              </select>
              <button type="submit" className="pp-btn pp-btn-primary" disabled={ragBusy}>
                {ragBusy ? "Thinking..." : "Ask RAG"}
              </button>
            </form>
            {ragAnswer && (
              <div className="pp-alert pp-alert-info pp-spacer" style={{ whiteSpace: "pre-wrap" }}>
                <strong>Resume Agent ({ragAnswer.chunks_used} chunks used):</strong>
                <div style={{ marginTop: "0.4rem" }}>{ragAnswer.answer}</div>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
