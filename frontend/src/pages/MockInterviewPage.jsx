import React, { useEffect, useState } from "react";
import { PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer, Tooltip } from "recharts";
import { apiFetch } from "../api/client";
import AudioRecorder from "../components/AudioRecorder";
import ConfettiBurst from "../components/ConfettiBurst";
import VoiceOrb from "../components/VoiceOrb";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

export default function MockInterviewPage() {
  const { refreshUser } = useAuth();
  const { chartPalette } = useTheme();
  const [company, setCompany] = useState("Zoho");
  const [role, setRole] = useState("Software Engineer");
  const [mode, setMode] = useState("text");
  const [language, setLanguage] = useState("en");

  const [history, setHistory] = useState([]);
  const [input, setInput] = useState("");
  const [started, setStarted] = useState(false);
  const [evaluation, setEvaluation] = useState(null);
  const [past, setPast] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [audioUrl, setAudioUrl] = useState(null);
  const [celebrate, setCelebrate] = useState(false);

  const loadPast = () => {
    apiFetch("/api/interview/history").then((d) => setPast(d.history || [])).catch(() => {});
  };

  useEffect(() => {
    loadPast();
    return () => {
      if (audioUrl) URL.revokeObjectURL(audioUrl);
    };
  }, []);

  const speakText = async (text) => {
    try {
      const blob = await apiFetch("/api/voice/tts", { method: "POST", body: { text } });
      if (audioUrl) URL.revokeObjectURL(audioUrl);
      setAudioUrl(URL.createObjectURL(blob));
    } catch {
      // Optional TTS failure should not block interview
    }
  };

  const handleStart = async () => {
    setError("");
    setEvaluation(null);
    setBusy(true);
    try {
      const data = await apiFetch("/api/interview/start", {
        method: "POST",
        body: { company_name: company, role_title: role, interview_mode: mode, language },
      });
      setHistory(data.history || []);
      setStarted(true);
      if (mode === "voice" && data.question) speakText(data.question);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleSend = async (e) => {
    e?.preventDefault();
    if (!input.trim()) return;
    setError("");
    setBusy(true);
    const answerText = input.trim();
    setInput("");
    try {
      const data = await apiFetch("/api/interview/turn", {
        method: "POST",
        body: { company_name: company, role_title: role, language, history, answer: answerText },
      });
      setHistory(data.history || []);
      if (mode === "voice" && data.reply) speakText(data.reply);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleComplete = async () => {
    setError("");
    setBusy(true);
    try {
      const data = await apiFetch("/api/interview/complete", {
        method: "POST",
        body: { company_name: company, role_title: role, interview_mode: mode, language, history },
      });
      setEvaluation(data);
      setStarted(false);
      setCelebrate(true);
      setTimeout(() => setCelebrate(false), 2000);
      loadPast();
      refreshUser();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const radarData = evaluation
    ? [
        { metric: "Communication", score: evaluation.communication_score },
        { metric: "Technical", score: evaluation.technical_score },
        { metric: "Confidence", score: evaluation.confidence_score },
        { metric: "Overall", score: evaluation.overall_score },
      ]
    : [];

  return (
    <div>
      <ConfettiBurst show={celebrate} />
      <h1>🎤 AI Mock Interview</h1>
      <p className="pp-muted">Interactive multi-turn mock interview supporting text, voice I/O, English, Tamil, and Bilingual modes.</p>
      {error && <div className="pp-alert pp-alert-error">{error}</div>}

      {!started && (
        <div className="pp-card">
          <div className="pp-row">
            <input className="pp-input" style={{ width: 170 }} value={company} onChange={(e) => setCompany(e.target.value)} placeholder="Company" />
            <input className="pp-input" style={{ flex: 1, minWidth: 180 }} value={role} onChange={(e) => setRole(e.target.value)} placeholder="Role" />
            <select className="pp-select" style={{ width: 120 }} value={mode} onChange={(e) => setMode(e.target.value)}>
              <option value="text">Text Mode</option>
              <option value="voice">Voice Mode</option>
            </select>
            <select className="pp-select" style={{ width: 150 }} value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="en">English</option>
              <option value="bilingual">Tamil + EN</option>
              <option value="ta">தமிழ்</option>
            </select>
            <button type="button" className="pp-btn pp-btn-primary" onClick={handleStart} disabled={busy}>
              {busy ? "Starting..." : "Start Interview"}
            </button>
          </div>
        </div>
      )}

      {started && (
        <div className="pp-card pp-spacer">
          <div className="pp-between" style={{ marginBottom: "0.5rem" }}>
            <div className="pp-row">
              <strong>Live Interview Stage: {company} – {role}</strong>
              <span className="pp-pill">{mode.toUpperCase()}</span>
              <div className="pp-seg-group">
                {[["en", "EN"], ["ta", "தமிழ்"], ["bilingual", "Tanglish"]].map(([val, lbl]) => (
                  <button key={val} type="button" className={`pp-seg-btn ${language === val ? "active" : ""}`} onClick={() => setLanguage(val)}>
                    {lbl}
                  </button>
                ))}
              </div>
            </div>
            <button type="button" className="pp-btn pp-btn-danger pp-btn-sm" onClick={handleComplete} disabled={busy}>
              Finish & Evaluate (+75 XP)
            </button>
          </div>
          <VoiceOrb active={busy || Boolean(audioUrl)} caption={busy ? "AI Interviewer is thinking..." : "Speak or type your answer below"} />
          <div className="pp-chat-box">
            {history.map((m, i) => (
              <div key={i} className={`pp-msg ${m.role === "candidate" ? "pp-msg-user" : "pp-msg-ai"}`}>
                <div className="pp-msg-meta">{m.role === "candidate" ? "You" : "AI Interviewer"}</div>
                {m.content}
              </div>
            ))}
          </div>
          {audioUrl && <audio controls autoPlay src={audioUrl} style={{ width: "100%", marginBottom: "0.7rem" }} />}
          <form className="pp-row" onSubmit={handleSend}>
            <input
              className="pp-input"
              style={{ flex: 1, minWidth: 200 }}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your answer or click Speak..."
              disabled={busy}
            />
            <AudioRecorder language={language} onTranscript={(txt) => setInput((prev) => (prev ? `${prev} ${txt}` : txt))} disabled={busy} />
            <button type="submit" className="pp-btn pp-btn-primary" disabled={busy || !input.trim()}>
              {busy ? "..." : "Send"}
            </button>
          </form>
        </div>
      )}

      {evaluation && (
        <div className="pp-card pp-spacer pp-animate-pop">
          <div className="pp-between">
            <h3 className="pp-card-title" style={{ margin: 0 }}>Evaluation Report ({evaluation.overall_score}/100)</h3>
            <span className="pp-pill pp-pill-success">+{evaluation.gamification?.xp_awarded || 75} XP</span>
          </div>
          <div className="pp-grid-2 pp-spacer">
            <div style={{ width: "100%", height: 240 }}>
              <ResponsiveContainer>
                <RadarChart data={radarData}>
                  <PolarGrid stroke={chartPalette.grid} />
                  <PolarAngleAxis dataKey="metric" tick={{ fill: chartPalette.tick, fontSize: 12 }} />
                  <Tooltip contentStyle={chartPalette.tooltip} />
                  <Radar dataKey="score" stroke={chartPalette.primary} fill={chartPalette.secondary} fillOpacity={0.35} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
            <div>
              <strong>✅ Strengths</strong>
              <ul>{(evaluation.strengths || []).map((s, i) => <li key={i}>{s}</li>)}</ul>
              <strong>🎯 Improvements</strong>
              <ul>{(evaluation.improvements || []).map((s, i) => <li key={i}>{s}</li>)}</ul>
            </div>
          </div>
        </div>
      )}

      {past.length > 0 && (
        <div className="pp-card pp-spacer">
          <h3 className="pp-card-title">Past Mock Interviews</h3>
          <div className="pp-table-wrap">
            <table className="pp-table">
              <thead><tr><th>Company</th><th>Role</th><th>Mode</th><th>Lang</th><th>Overall</th></tr></thead>
              <tbody>
                {past.map((p) => (
                  <tr key={p.id}>
                    <td>{p.company_name}</td>
                    <td>{p.role_title}</td>
                    <td>{p.interview_mode}</td>
                    <td>{p.language}</td>
                    <td><span className="pp-pill">{p.overall_score}%</span></td>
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
